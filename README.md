# DT048 – Phân loại thiết bị IoT từ dấu vết lưu lượng thụ động & Đánh giá bền vững sau cập nhật Firmware

Đồ án cuối kỳ học phần **An toàn Bảo mật Hệ thống thông tin (2026)** – HCMUNRE  
**Sinh viên:** Nguyễn Phạm Đông Dương (`1150080047`) | **GVHD:** Huỳnh Phạm Trọng

## 1. Giới thiệu & Bài báo nền
- Bài báo nền Q1: *Doing cybersecurity at home: A human-centred approach for mitigating attacks in AI-enabled home devices* — Vasalou et al., *Computers & Security*, Vol. 148 (2025), DOI: `10.1016/j.cose.2024.104112`.
- Dữ liệu: **TON_IoT** (`train_test_network.csv`, UNSW Canberra, CC BY 4.0) — link tải dự phòng nếu tệp vượt giới hạn upload web: https://huggingface.co/datasets/codymlewis/TON_IoT_network/resolve/main/train_test_network.csv (checksum SHA256 lưu trong `manifest.json`).
- Mô hình: So sánh **Baseline LightGBM** với **Robust-LGBM** (chống Firmware Drift) + **Isolation Forest** (phát hiện thiết bị lạ OOD), giải thích bằng **SHAP** và triển khai **Web App Demo (Streamlit)**.

## 2. Kết quả chính (3 seeds: 42, 100, 2026 — Mean ± Std)
| Chỉ số | Baseline (LightGBM) | Cải tiến (Robust-LGBM + OOD) |
| :--- | :---: | :---: |
| Macro-F1 (Clean) | `0.9398 ± 0.0028` | `0.8405 ± 0.0002` |
| Macro-F1 (Firmware Drift 0.40) | `0.2873 ± 0.0230` | **`0.8090 ± 0.0093`** |
| Mức suy giảm Drift (ΔF1) | `0.6525 ± 0.0240` | **`0.0315 ± 0.0092`** |
| Unknown-Device Rejection AUROC | `0.3356 ± 0.0045` | **`0.6559 ± 0.0066`** |
| Thời gian huấn luyện | `26.1929 ± 28.0375 s` | `35.7762 ± 9.9317 s` |
| Độ trễ suy luận (/1.000 flows) | `133.9082 ± 42.7960 ms` | `193.2139 ± 41.9486 ms` |

## 3. Hướng dẫn cài đặt & chạy lại (Windows PowerShell)
```powershell
git clone [https://github.com/thangkhovotri-byte/dt48cuoiki.git](https://github.com/thangkhovotri-byte/dt48cuoiki.git)
cd dt48cuoiki
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# (Tùy chọn) Huấn luyện lại 3 seeds & xuất 5 biểu đồ
python train_and_eval.py

# Chạy Web App Demo tại http://localhost:8501
streamlit run app_demo.py
```

## 4. Kịch bản Demo nhanh
- **Tab 1 (Firmware Drift):** Mẫu **`18`**, cường độ `0.40` (Ground Truth `Device_3`) — Baseline đoán sai `Device_4` (`55.05%`), Robust-LGBM đoán đúng `Device_3` (`98.83%`).
- **Tab 2 (OOD Detection):** Nguồn **Unknown Device** (mẫu `10`, ngưỡng `0.0`) để xem cảnh báo từ chối thiết bị lạ từ Isolation Forest.
- **Tab 3 (Dashboard):** Bảng chỉ số tổng hợp và 5 biểu đồ (`fig1`–`fig5`).
