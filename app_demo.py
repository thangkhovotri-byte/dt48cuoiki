import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="DT048 - IoT Device Classification Demo", layout="wide")

@st.cache_resource
def load_assets():
    bundle = joblib.load("model_bundle.joblib")
    with open("results_summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)
    return bundle, summary

def apply_drift_single(row_df, intensity, seed=42):
    if intensity <= 0:
        return row_df.copy()
    rng = np.random.default_rng(seed)
    X_d = row_df.copy().astype(float)
    drift_cols = [c for c in ['duration', 'src_bytes', 'dst_bytes', 'src_ip_bytes', 'dst_ip_bytes'] if c in X_d.columns]
    for c in drift_cols:
        scale = rng.uniform(1.0 + intensity * 0.5, 1.0 + intensity * 1.5)
        noise = rng.normal(0, abs(X_d[c].iloc[0]) * intensity * 0.5 + 1.0)
        X_d[c] = max(0.0, X_d[c].iloc[0] * scale + noise)
    if 'src_port' in X_d.columns:
        X_d['src_port'] = (X_d['src_port'].iloc[0] + rng.integers(2000, 15000)) % 65535
    return X_d

bundle, summary = load_assets()
clf_base = bundle["clf_base"]
clf_rob = bundle["clf_rob"]
scaler = bundle["scaler"]
iso_forest = bundle["iso_forest"]
FEATURES = bundle["features"]
ROBUST_FEATURES = bundle["robust_features"]
device_names = bundle["device_names"]
X_known_sample = bundle["sample_known_X"]
y_known_sample = bundle["sample_known_y"]
X_unk_sample = bundle["sample_unknown_X"]

st.title("🛡️ DT048: Phân loại thiết bị IoT từ lưu lượng mạng thụ động")
st.caption("Đồ án Cuối kỳ – An toàn Bảo mật Hệ thống thông tin | Mô hình: Baseline LightGBM vs. Robust-LGBM + Isolation Forest (OOD)")

tab1, tab2, tab3 = st.tabs([
    "📡 1. Phân loại & Mô phỏng Firmware Drift",
    "🚨 2. Phát hiện Thiết bị lạ (OOD)",
    "📊 3. Tổng hợp Kết quả & Biểu đồ"
])

# ==========================================================
# TAB 1: PHÂN LOẠI & MÔ PHỎNG FIRMWARE DRIFT
# ==========================================================
with tab1:
    st.subheader("Kiểm thử độ bền vững trước cập nhật Firmware (Firmware Drift)")
    col_cfg1, col_cfg2 = st.columns(2)
    with col_cfg1:
        sample_idx = st.slider("Chọn mẫu luồng mạng (Known Device Test Sample)", 0, len(X_known_sample) - 1, 5)
    with col_cfg2:
        drift_level = st.slider("Cường độ nhiễu Firmware Drift (0.0 = Gốc, 0.4 = Cập nhật Firmware)", 0.0, 0.6, 0.4, 0.05)

    row_orig = X_known_sample.iloc[[sample_idx]]
    true_label = device_names[y_known_sample[sample_idx]]
    row_drifted = apply_drift_single(row_orig, drift_level, seed=42 + sample_idx)

    # Dự đoán Baseline
    pred_b_idx = clf_base.predict(row_drifted[FEATURES])[0]
    prob_b = clf_base.predict_proba(row_drifted[FEATURES]).max()
    pred_b_name = device_names[pred_b_idx]

    # Dự đoán Robust-LGBM
    row_rob_scaled = scaler.transform(row_drifted[ROBUST_FEATURES])
    pred_r_idx = clf_rob.predict(row_rob_scaled)[0]
    prob_r = clf_rob.predict_proba(row_rob_scaled).max()
    pred_r_name = device_names[pred_r_idx]

    st.info(f"**Nhãn thiết bị thực tế (Ground Truth):** `{true_label}`")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### ❌ Baseline (LightGBM mặc định)")
        if pred_b_name == true_label:
            st.success(f"Dự đoán: **{pred_b_name}** (Độ tin cậy: {prob_b:.2%}) — ĐÚNG")
        else:
            st.error(f"Dự đoán: **{pred_b_name}** (Độ tin cậy: {prob_b:.2%}) — SAI DO DRIFT")
    with c2:
        st.markdown("### ✅ Cải tiến (Robust-LGBM)")
        if pred_r_name == true_label:
            st.success(f"Dự đoán: **{pred_r_name}** (Độ tin cậy: {prob_r:.2%}) — ĐÚNG")
        else:
            st.error(f"Dự đoán: **{pred_r_name}** (Độ tin cậy: {prob_r:.2%}) — SAI")

    with st.expander("Xem chi tiết đặc trưng luồng mạng trước và sau Drift"):
        comp_df = pd.concat([row_orig[FEATURES].assign(Trang_thai="Gốc (Clean)"),
                             row_drifted[FEATURES].assign(Trang_thai=f"Sau Drift ({drift_level})")])
        st.dataframe(comp_df.set_index("Trang_thai"), use_container_width=True)

# ==========================================================
# TAB 2: PHÁT HIỆN THIẾT BỊ LẠ (UNKNOWN-DEVICE REJECTION)
# ==========================================================
with tab2:
    st.subheader("Cơ chế từ chối thiết bị lạ bằng Isolation Forest (OOD Detection)")
    source_type = st.radio("Chọn nguồn lưu lượng đầu vào:", ["Thiết bị đã biết (Known Device)", "Thiết bị lạ chưa từng huấn luyện (Unknown Device)"], horizontal=True)
    
    if "Known" in source_type:
        idx_ood = st.slider("Chọn mẫu Known", 0, len(X_known_sample) - 1, 10, key="ood_k")
        row_ood = X_known_sample.iloc[[idx_ood]]
        actual_status = f"Thiết bị đã biết ({device_names[y_known_sample[idx_ood]]})"
    else:
        idx_ood = st.slider("Chọn mẫu Unknown", 0, len(X_unk_sample) - 1, 10, key="ood_u")
        row_ood = X_unk_sample.iloc[[idx_ood]]
        actual_status = "Thiết bị lạ (Unknown Device)"

    threshold = st.slider("Ngưỡng quyết định OOD (Anomaly Score < Ngưỡng => Từ chối)", -0.20, 0.20, 0.0, 0.01)

    row_ood_scaled = scaler.transform(row_ood[ROBUST_FEATURES])
    ood_score = float(iso_forest.decision_function(row_ood_scaled)[0])
    pred_class = device_names[clf_rob.predict(row_ood_scaled)[0]]

    st.write(f"**Trạng thái thực tế:** `{actual_status}` | **Isolation Forest Score:** `{ood_score:.4f}`")

    if ood_score < threshold:
        st.error(f"🚨 **CẢNH BÁO: TỪ CHỐI THIẾT BỊ LẠ (UNKNOWN DEVICE DETECTED!)** — Score ({ood_score:.4f}) < Ngưỡng ({threshold:.2f}). Hệ thống không gán nhãn ép buộc.")
    else:
        st.success(f"✅ **THIẾT BỊ HỢP LỆ (KNOWN DEVICE)** — Phân loại: **{pred_class}** (Score: {ood_score:.4f} >= {threshold:.2f})")

# ==========================================================
# TAB 3: TỔNG HỢP KẾT QUẢ & BIỂU ĐỒ
# ==========================================================
with tab3:
    st.subheader("Kết quả thực nghiệm 3 seeds (Mean ± Std)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Baseline F1 (Drift)", summary["base_f1_drift"].split(" ± ")[0], "-0.653 tụt", delta_color="inverse")
    m2.metric("Robust-LGBM F1 (Drift)", summary["rob_f1_drift"].split(" ± ")[0], "-0.032 tụt")
    m3.metric("Baseline OOD AUROC", summary["base_unk_auroc"].split(" ± ")[0])
    m4.metric("Isolation Forest OOD AUROC", summary["rob_unk_ood_auroc"].split(" ± ")[0], "+0.320 tăng")

    col_img1, col_img2 = st.columns(2)
    with col_img1:
        st.image("fig1_drift_comparison.png", caption="Fig 1: So sánh suy giảm hiệu năng sau Firmware Drift")
        st.image("fig3_shap_explainability.png", caption="Fig 3: Giải thích mô hình bằng SHAP")
        st.image("fig5_ablation_study.png", caption="Fig 5: Ablation Study đóng góp từng cải tiến")
    with col_img2:
        st.image("fig2_unknown_rejection_ood.png", caption="Fig 2: Phát hiện thiết bị lạ bằng Isolation Forest")
        st.image("fig4_confusion_matrix.png", caption="Fig 4: Confusion Matrix trên dữ liệu Drift")