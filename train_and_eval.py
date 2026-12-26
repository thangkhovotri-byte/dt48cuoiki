import os, json, time, hashlib, platform
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import lightgbm as lgb
import shap
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, RobustScaler
from sklearn.ensemble import IsolationForest
from sklearn.metrics import f1_score, roc_auc_score, confusion_matrix

plt.rcParams['figure.dpi'] = 150
CSV_PATH = "train_test_network.csv"
SEEDS = [42, 100, 2026]
TOP_KNOWN_DEVICES = 6
UNKNOWN_DEVICES = 2
SAMPLE_LIMIT = 60000

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def simulate_firmware_drift(X_df, seed=42, intensity=0.40):
    rng = np.random.default_rng(seed)
    X_drift = X_df.copy().astype(float)
    drift_cols = [c for c in ['duration', 'src_bytes', 'dst_bytes', 'src_ip_bytes', 'dst_ip_bytes'] if c in X_drift.columns]
    for c in drift_cols:
        scale = rng.uniform(1.0 + intensity * 0.5, 1.0 + intensity * 1.5, size=len(X_drift))
        noise = rng.normal(0, X_drift[c].std() * intensity + 1e-3, size=len(X_drift))
        X_drift[c] = np.clip(X_drift[c] * scale + noise, 0, None)
    if 'src_port' in X_drift.columns:
        X_drift['src_port'] = (X_drift['src_port'] + rng.integers(1000, 15000, size=len(X_drift))) % 65535
    return X_drift

# ==========================================================
# 1. ĐỌC DỮ LIỆU, CHECKSUM & TIỀN XỬ LÝ CHỐNG LEAKAGE
# ==========================================================
print("[1/7] Đang đọc TON_IoT, tính SHA256 và làm sạch...")
file_hash = sha256_file(CSV_PATH)
df_raw = pd.read_csv(CSV_PATH, low_memory=False)
raw_rows = len(df_raw)
df = df_raw.drop_duplicates().copy()
dedup_rows = len(df)

ip_counts = df['src_ip'].value_counts()
selected_ips = ip_counts.index[:TOP_KNOWN_DEVICES + UNKNOWN_DEVICES].tolist()
known_ips = selected_ips[:TOP_KNOWN_DEVICES]
unknown_ips = selected_ips[TOP_KNOWN_DEVICES:]

df_sub = df[df['src_ip'].isin(selected_ips)].copy()
if len(df_sub) > SAMPLE_LIMIT:
    df_sub = df_sub.sample(n=SAMPLE_LIMIT, random_state=42)

NUMERIC_COLS = [
    'duration', 'src_bytes', 'dst_bytes', 'missed_bytes',
    'src_pkts', 'src_ip_bytes', 'dst_pkts', 'dst_ip_bytes',
    'src_port', 'dst_port'
]
CAT_COLS = ['proto', 'service', 'conn_state']
FEATURES = [c for c in NUMERIC_COLS + CAT_COLS if c in df_sub.columns]
ROBUST_FEATURES = [c for c in FEATURES if c != 'src_port']

cat_encoders = {}
for c in NUMERIC_COLS:
    if c in df_sub.columns:
        df_sub[c] = pd.to_numeric(df_sub[c], errors='coerce').fillna(0.0)
for c in CAT_COLS:
    if c in df_sub.columns:
        df_sub[c] = df_sub[c].astype(str).fillna('unknown')
        le_c = LabelEncoder()
        df_sub[c] = le_c.fit_transform(df_sub[c])
        cat_encoders[c] = le_c

manifest = {
    "dataset": "TON_IoT (train_test_network.csv)",
    "source": "https://research.unsw.edu.au/projects/toniot-datasets",
    "license": "CC BY 4.0 (UNSW Canberra)",
    "sha256": file_hash,
    "raw_rows": raw_rows,
    "deduplicated_rows": dedup_rows,
    "features_used": FEATURES,
    "robust_features": ROBUST_FEATURES,
    "known_devices": known_ips,
    "unknown_devices": unknown_ips,
    "seeds": SEEDS,
    "hardware": platform.processor(),
    "python_version": platform.python_version(),
    "lightgbm_version": lgb.__version__
}
with open("manifest.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

df_known = df_sub[df_sub['src_ip'].isin(known_ips)].copy()
df_unknown = df_sub[df_sub['src_ip'].isin(unknown_ips)].copy()

le_y = LabelEncoder()
y_known = le_y.fit_transform(df_known['src_ip'])
device_names = [f"Device_{i+1}" for i in range(len(le_y.classes_))]
X_known = df_known[FEATURES].copy()
X_unknown = df_unknown[FEATURES].copy()

# ==========================================================
# 2. THỰC NGHIỆM 3 SEEDS: BASELINE vs. ROBUST-LGBM + OOD
# ==========================================================
print("[2/7] Đang chạy thực nghiệm 3 seeds (Baseline vs. Robust-LGBM + Isolation Forest)...")
records = []
ablation_records = []

for seed in SEEDS:
    X_tr, X_te, y_tr, y_te = train_test_split(
        X_known, y_known, test_size=0.2, stratify=y_known, random_state=seed
    )
    X_te_drift = simulate_firmware_drift(X_te, seed=seed, intensity=0.40)
    y_unk_true = np.concatenate([np.ones(len(X_te)), np.zeros(len(X_unknown))])

    # --- A. BASELINE: LightGBM mặc định ---
    t0 = time.perf_counter()
    clf_base = lgb.LGBMClassifier(random_state=seed, n_estimators=100, verbose=-1)
    clf_base.fit(X_tr, y_tr)
    train_s_base = time.perf_counter() - t0

    t1 = time.perf_counter()
    p_clean_b = clf_base.predict(X_te)
    infer_ms_b = (time.perf_counter() - t1) * 1000 / len(X_te) * 1000
    p_drift_b = clf_base.predict(X_te_drift)

    f1_clean_b = f1_score(y_te, p_clean_b, average='macro')
    f1_drift_b = f1_score(y_te, p_drift_b, average='macro')

    prob_k_b = clf_base.predict_proba(X_te).max(axis=1)
    prob_u_b = clf_base.predict_proba(X_unknown).max(axis=1)
    auroc_unk_b = roc_auc_score(y_unk_true, np.concatenate([prob_k_b, prob_u_b]))

    # --- ABLATION 1: Chỉ bỏ src_port ---
    clf_ab1 = lgb.LGBMClassifier(random_state=seed, n_estimators=100, verbose=-1)
    clf_ab1.fit(X_tr[ROBUST_FEATURES], y_tr)
    ab1_clean = f1_score(y_te, clf_ab1.predict(X_te[ROBUST_FEATURES]), average='macro')
    ab1_drift = f1_score(y_te, clf_ab1.predict(X_te_drift[ROBUST_FEATURES]), average='macro')

    # --- ABLATION 2: Bỏ src_port + RobustScaler ---
    scaler = RobustScaler()
    X_tr_r = scaler.fit_transform(X_tr[ROBUST_FEATURES])
    X_te_r = scaler.transform(X_te[ROBUST_FEATURES])
    X_te_drift_r = scaler.transform(X_te_drift[ROBUST_FEATURES])
    X_unk_r = scaler.transform(X_unknown[ROBUST_FEATURES])

    clf_ab2 = lgb.LGBMClassifier(random_state=seed, n_estimators=100, class_weight='balanced', verbose=-1)
    clf_ab2.fit(X_tr_r, y_tr)
    ab2_clean = f1_score(y_te, clf_ab2.predict(X_te_r), average='macro')
    ab2_drift = f1_score(y_te, clf_ab2.predict(X_te_drift_r), average='macro')

    # --- B. FULL ROBUST-LGBM + ISOLATION FOREST (OOD) ---
    t0 = time.perf_counter()
    X_tr_aug = scaler.transform(simulate_firmware_drift(X_tr, seed=seed+1, intensity=0.25)[ROBUST_FEATURES])
    X_tr_comb = np.vstack([X_tr_r, X_tr_aug[:len(X_tr_r)//4]])
    y_tr_comb = np.concatenate([y_tr, y_tr[:len(X_tr_r)//4]])

    clf_rob = lgb.LGBMClassifier(
        random_state=seed, n_estimators=150, learning_rate=0.05,
        class_weight='balanced', reg_alpha=0.5, reg_lambda=1.0, verbose=-1
    )
    clf_rob.fit(X_tr_comb, y_tr_comb)

    # Bộ phát hiện thiết bị lạ (Isolation Forest) huấn luyện trên tập Known
    iso_forest = IsolationForest(n_estimators=150, contamination=0.05, random_state=seed, n_jobs=-1)
    iso_forest.fit(X_tr_r)
    train_s_rob = time.perf_counter() - t0

    t1 = time.perf_counter()
    p_clean_r = clf_rob.predict(X_te_r)
    infer_ms_r = (time.perf_counter() - t1) * 1000 / len(X_te_r) * 1000
    p_drift_r = clf_rob.predict(X_te_drift_r)

    f1_clean_r = f1_score(y_te, p_clean_r, average='macro')
    f1_drift_r = f1_score(y_te, p_drift_r, average='macro')

    # Điểm OOD từ Isolation Forest (cao = Known, thấp = Unknown)
    ood_k = iso_forest.decision_function(X_te_r)
    ood_u = iso_forest.decision_function(X_unk_r)
    auroc_unk_ood = roc_auc_score(y_unk_true, np.concatenate([ood_k, ood_u]))

    records.append({
        "seed": seed,
        "base_f1_clean": f1_clean_b, "base_f1_drift": f1_drift_b,
        "base_drift_drop": f1_clean_b - f1_drift_b, "base_unk_auroc": auroc_unk_b,
        "base_train_s": train_s_base, "base_infer_ms_1k": infer_ms_b,
        "rob_f1_clean": f1_clean_r, "rob_f1_drift": f1_drift_r,
        "rob_drift_drop": f1_clean_r - f1_drift_r, "rob_unk_ood_auroc": auroc_unk_ood,
        "rob_train_s": train_s_rob, "rob_infer_ms_1k": infer_ms_r,
    })

    ablation_records.append({
        "seed": seed,
        "Baseline_Clean": f1_clean_b, "Baseline_Drift": f1_drift_b,
        "NoPort_Clean": ab1_clean, "NoPort_Drift": ab1_drift,
        "NoPort_Scaler_Clean": ab2_clean, "NoPort_Scaler_Drift": ab2_drift,
        "Full_Robust_Clean": f1_clean_r, "Full_Robust_Drift": f1_drift_r,
    })

    # Lưu trạng thái seed cuối để vẽ hình và đóng gói cho Web App
    last_artifacts = (clf_base, clf_rob, scaler, iso_forest, X_te, y_te, p_drift_r, ood_k, ood_u)

res_df = pd.DataFrame(records)
res_df.to_csv("results_3runs.csv", index=False)

ab_df = pd.DataFrame(ablation_records)
ab_df.to_csv("ablation_study.csv", index=False)

summary = {col: f"{res_df[col].mean():.4f} ± {res_df[col].std():.4f}" for col in res_df.columns if col != "seed"}
with open("results_summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

print("\n=== KẾT QUẢ TỔNG HỢP CUỐI KỲ (3 SEEDS: MEAN ± STD) ===")
for k, v in summary.items():
    print(f"  {k:22s}: {v}")

clf_base, clf_rob, scaler, iso_forest, X_te, y_te, p_drift_r, ood_k, ood_u = last_artifacts

# ==========================================================
# 3. XUẤT 5 BIỂU ĐỒ CHO BÁO CÁO WORD
# ==========================================================
print("\n[3/7] Vẽ Fig 1: So sánh Drift Degradation...")
labels = ['Dữ liệu gốc (Clean)', 'Sau cập nhật Firmware (Drift)']
base_m = [res_df['base_f1_clean'].mean(), res_df['base_f1_drift'].mean()]
rob_m = [res_df['rob_f1_clean'].mean(), res_df['rob_f1_drift'].mean()]
x, w = np.arange(len(labels)), 0.32
fig, ax = plt.subplots(figsize=(7.5, 4.5))
b1 = ax.bar(x - w/2, base_m, w, label='Baseline (LightGBM)', color='#d9534f')
b2 = ax.bar(x + w/2, rob_m, w, label='Cải tiến (Robust-LGBM)', color='#2e86de')
ax.set_ylabel('Macro-F1 Score')
ax.set_title('Đánh giá suy giảm hiệu năng (Drift Degradation) sau cập nhật Firmware', fontweight='bold')
ax.set_xticks(x); ax.set_xticklabels(labels); ax.set_ylim(0, 1.12); ax.legend(); ax.grid(axis='y', linestyle='--', alpha=0.6)
for bars in [b1, b2]:
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.025, f"{h:.3f}", ha='center', fontweight='bold')
plt.tight_layout(); plt.savefig("fig1_drift_comparison.png"); plt.close()

print("[4/7] Vẽ Fig 2: Unknown-Device Rejection (Isolation Forest OOD)...")
plt.figure(figsize=(7.5, 4.2))
plt.hist(ood_k, bins=30, alpha=0.65, label='Thiết bị đã biết (Known)', color='#2ecc71', density=True)
plt.hist(ood_u, bins=30, alpha=0.65, label='Thiết bị lạ (Unknown)', color='#e67e22', density=True)
plt.axvline(0.0, color='red', linestyle='--', linewidth=1.8, label='Ngưỡng OOD (Score = 0.0)')
plt.title(f'Phát hiện thiết bị lạ bằng Isolation Forest (AUROC = {res_df["rob_unk_ood_auroc"].mean():.3f})', fontweight='bold')
plt.xlabel('Isolation Forest Anomaly Score (Càng thấp càng giống thiết bị lạ)')
plt.ylabel('Mật độ (Density)'); plt.legend(); plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout(); plt.savefig("fig2_unknown_rejection_ood.png"); plt.close()

print("[5/7] Vẽ Fig 3: SHAP Explainability...")
X_shap = X_te.sample(n=min(500, len(X_te)), random_state=42)
explainer = shap.TreeExplainer(clf_base)
shap_vals = explainer.shap_values(X_shap)
if isinstance(shap_vals, list):
    mean_abs_shap = np.mean([np.abs(sv).mean(axis=0) for sv in shap_vals], axis=0)
elif shap_vals.ndim == 3:
    mean_abs_shap = np.abs(shap_vals).mean(axis=(0, 2))
else:
    mean_abs_shap = np.abs(shap_vals).mean(axis=0)
imp_df = pd.DataFrame({'feature': X_shap.columns, 'importance': mean_abs_shap}).sort_values('importance', ascending=True)
plt.figure(figsize=(7.5, 4.5))
plt.barh(imp_df['feature'], imp_df['importance'], color='#6c5ce7')
plt.title('Giải thích mô hình bằng SHAP (Mean |SHAP value|)', fontweight='bold')
plt.xlabel('Mức độ ảnh hưởng đến phân loại thiết bị'); plt.grid(axis='x', linestyle='--', alpha=0.5)
plt.tight_layout(); plt.savefig("fig3_shap_explainability.png"); plt.close()

print("[6/7] Vẽ Fig 4 (Confusion Matrix) & Fig 5 (Ablation Study)...")
cm = confusion_matrix(y_te, p_drift_r)
plt.figure(figsize=(6.8, 5.5))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=device_names, yticklabels=device_names)
plt.title('Confusion Matrix — Robust-LGBM trên dữ liệu Firmware Drift', fontweight='bold')
plt.xlabel('Nhãn dự đoán'); plt.ylabel('Nhãn thực tế')
plt.tight_layout(); plt.savefig("fig4_confusion_matrix.png"); plt.close()

ab_labels = ['Baseline', 'Bỏ src_port', '+ RobustScaler', 'Full Robust-LGBM']
ab_clean_m = [ab_df['Baseline_Clean'].mean(), ab_df['NoPort_Clean'].mean(), ab_df['NoPort_Scaler_Clean'].mean(), ab_df['Full_Robust_Clean'].mean()]
ab_drift_m = [ab_df['Baseline_Drift'].mean(), ab_df['NoPort_Drift'].mean(), ab_df['NoPort_Scaler_Drift'].mean(), ab_df['Full_Robust_Drift'].mean()]
x_ab = np.arange(len(ab_labels))
fig, ax = plt.subplots(figsize=(8.0, 4.5))
ax.bar(x_ab - 0.18, ab_clean_m, 0.35, label='Macro-F1 (Clean)', color='#74b9ff')
ax.bar(x_ab + 0.18, ab_drift_m, 0.35, label='Macro-F1 (Drift)', color='#0984e3')
ax.set_xticks(x_ab); ax.set_xticklabels(ab_labels); ax.set_ylim(0, 1.12)
ax.set_ylabel('Macro-F1 Score'); ax.set_title('Ablation Study — Đóng góp của từng thành phần cải tiến', fontweight='bold')
ax.legend(); ax.grid(axis='y', linestyle='--', alpha=0.5)
for i in range(len(ab_labels)):
    ax.text(x_ab[i] - 0.18, ab_clean_m[i] + 0.02, f"{ab_clean_m[i]:.3f}", ha='center', fontsize=9)
    ax.text(x_ab[i] + 0.18, ab_drift_m[i] + 0.02, f"{ab_drift_m[i]:.3f}", ha='center', fontsize=9, fontweight='bold')
plt.tight_layout(); plt.savefig("fig5_ablation_study.png"); plt.close()

# ==========================================================
# 4. LƯU MODEL BUNDLE CHO WEB APP DEMO & CHẠY TESTS
# ==========================================================
print("[7/7] Lưu model_bundle.joblib và chạy Unit/Negative Tests...")
bundle = {
    "clf_base": clf_base,
    "clf_rob": clf_rob,
    "scaler": scaler,
    "iso_forest": iso_forest,
    "features": FEATURES,
    "robust_features": ROBUST_FEATURES,
    "device_names": device_names,
    "known_ips": known_ips,
    "sample_known_X": X_te.iloc[:100].reset_index(drop=True),
    "sample_known_y": y_te[:100],
    "sample_unknown_X": X_unknown.iloc[:100].reset_index(drop=True),
}
joblib.dump(bundle, "model_bundle.joblib")

bad_input = X_te.iloc[:5].copy()
bad_input.iloc[0, 0] = np.nan
bad_input.iloc[1, 1] = -999999
assert len(clf_base.predict(bad_input)) == 5, "FAIL: Model không xử lý được dữ liệu lỗi!"
assert len({'src_ip', 'dst_ip', 'label', 'type'}.intersection(set(FEATURES))) == 0, "FAIL: Phát hiện rò rỉ dữ liệu!"
print("   -> ALL TESTS PASSED! Đã xuất 5 biểu đồ PNG, file JSON/CSV và model_bundle.joblib.")