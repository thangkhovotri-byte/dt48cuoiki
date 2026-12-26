import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

# Bảng màu đồng bộ với slide nền xanh đậm của bạn
NAVY = RGBColor(15, 32, 52)
TEAL = RGBColor(15, 118, 110)
LIGHT_TEAL = RGBColor(45, 212, 191)
WHITE = RGBColor(255, 255, 255)
BG_LIGHT = RGBColor(248, 250, 252)
CARD_BG = RGBColor(241, 245, 249)
TEXT_DARK = RGBColor(30, 41, 59)
TEXT_MUTED = RGBColor(100, 116, 139)
RED = RGBColor(220, 38, 38)

def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_header(slide, title_text, subtitle_tag=""):
    set_bg(slide, WHITE)
    # Thanh nhấn màu xanh trên cùng
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    if subtitle_tag:
        tb_tag = slide.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(12), Inches(0.3))
        p = tb_tag.text_frame.paragraphs[0]
        p.text = subtitle_tag
        p.font.name = "Arial"
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = TEAL

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.55), Inches(12.1), Inches(0.65))
    p = tb.text_frame.paragraphs[0]
    p.text = title_text
    p.font.name = "Arial"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = NAVY

def add_bullets(slide, left, top, width, height, items, font_size=16, space_after=10):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = "• " + lead + " "
            r1.font.name = "Arial"
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
            r2 = p.add_run()
            r2.text = body
            r2.font.name = "Arial"
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = TEXT_DARK
        else:
            p.text = "• " + item
            p.font.name = "Arial"
            p.font.size = Pt(font_size)
            p.font.color.rgb = TEXT_DARK
    return tb

def add_image_or_placeholder(slide, img_path, left, top, max_width, placeholder_text):
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, left, top, width=max_width)
    else:
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, max_width, Inches(4.0))
        box.fill.solid()
        box.fill.fore_color.rgb = CARD_BG
        box.line.color.rgb = TEAL
        tf = box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.text = placeholder_text
        p.font.name = "Arial"
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = TEAL

# ==========================================================
# SLIDE 1: TRANG BÌA (NỀN XANH ĐẬM)
# ==========================================================
s1 = prs.slides.add_slide(blank_layout)
set_bg(s1, NAVY)

tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.4), Inches(11.5), Inches(0.5))
p = tb.text_frame.paragraphs[0]
p.text = "BÁO CÁO ĐỒ ÁN CUỐI KỲ • HỌC PHẦN AN TOÀN BẢO MẬT HỆ THỐNG THÔNG TIN"
p.font.name = "Arial"; p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = LIGHT_TEAL

tb_t = s1.shapes.add_textbox(Inches(0.9), Inches(2.1), Inches(11.5), Inches(1.8))
tf = tb_t.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "DT048 – Phân loại thiết bị IoT từ dấu vết lưu lượng thụ động"
p.font.name = "Arial"; p.font.size = Pt(40); p.font.bold = True; p.font.color.rgb = WHITE

tb_sub = s1.shapes.add_textbox(Inches(0.9), Inches(3.8), Inches(11.0), Inches(0.8))
tf = tb_sub.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Đánh giá suy giảm hiệu năng sau cập nhật Firmware, phát hiện thiết bị lạ (OOD) và triển khai Web App Demo"
p.font.name = "Arial"; p.font.size = Pt(20); p.font.color.rgb = RGBColor(203, 213, 225)

line = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(4.85), Inches(1.8), Inches(0.06))
line.fill.solid(); line.fill.fore_color.rgb = LIGHT_TEAL; line.line.fill.background()

tb_info = s1.shapes.add_textbox(Inches(0.9), Inches(5.2), Inches(11.0), Inches(1.4))
tf = tb_info.text_frame; tf.word_wrap = True
for idx, txt in enumerate([
    "Sinh viên thực hiện: Nguyễn Phạm Đông Dương   |   MSSV: 1150080047   |   Lớp: 11 ĐH THMT",
    "Giảng viên hướng dẫn: Thầy Huỳnh Phạm Trọng"
]):
    p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
    p.text = txt; p.space_after = Pt(8)
    p.font.name = "Arial"; p.font.size = Pt(17); p.font.color.rgb = WHITE

# ==========================================================
# SLIDE 2: 1. GIỚI THIỆU ĐỀ TÀI & BÀI BÁO NỀN Q1
# ==========================================================
s2 = prs.slides.add_slide(blank_layout)
add_header(s2, "1. Giới thiệu đề tài & Bài báo nền Q1", "TỔNG QUAN")
add_bullets(s2, Inches(0.7), Inches(1.45), Inches(11.9), Inches(5.4), [
    ("Bối cảnh:", "Các thiết bị IoT gia đình cần được nhận diện tự động qua lưu lượng mạng thụ động (không cần giải mã payload) để quản lý bảo mật. Tuy nhiên, khi thiết bị cập nhật firmware, hành vi mạng thay đổi gây suy giảm mô hình (drift)."),
    ("Bài báo nền (Q1):", "Doing cybersecurity at home: A human-centred approach for mitigating attacks in AI-enabled home devices (Vasalou et al., Computers & Security, Vol. 148, 2025, DOI: 10.1016/j.cose.2024.104112)."),
    ("Hạn chế 1 – Khảo sát thủ công:", "Bài báo thiên về nghiên cứu thực địa (10 hộ gia đình tại Anh, không công khai dữ liệu), thiếu pipeline tự động phân loại thiết bị ở tầng mạng."),
    ("Hạn chế 2 – Thiếu đánh giá Firmware Drift:", "Chưa đo lường mức độ sụt giảm hiệu năng của mô hình học máy khi thiết bị thay đổi phiên bản phần mềm."),
    ("Hạn chế 3 – Thiếu lọc thiết bị lạ & XAI tầng mạng:", "Chưa có cơ chế từ chối thiết bị lạ (Unknown-Device Rejection) và giải thích tầm quan trọng đặc trưng lưu lượng bằng SHAP.")
], font_size=18, space_after=16)

# ==========================================================
# SLIDE 3: 2. MỤC TIÊU NGHIÊN CỨU
# ==========================================================
s3 = prs.slides.add_slide(blank_layout)
add_header(s3, "2. Mục tiêu đồ án", "MỤC TIÊU & PHẠM VI")

tb_m = s3.shapes.add_textbox(Inches(0.7), Inches(1.4), Inches(11.9), Inches(0.9))
tf = tb_m.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Mục tiêu chung: Xây dựng khung thực nghiệm phân loại thiết bị IoT bằng LightGBM trên tập dữ liệu TON_IoT, khắc phục suy giảm sau cập nhật Firmware, phát hiện thiết bị lạ và đóng gói thành ứng dụng Demo."
p.font.name = "Arial"; p.font.size = Pt(18); p.font.bold = True; p.font.color.rgb = NAVY

cards = [
    ("Mục tiêu 1: Phân loại thụ động", "Phân loại chính xác 6 nhóm thiết bị IoT từ đặc trưng luồng mạng Zeek (TON_IoT) mà không sử dụng địa chỉ IP hay nội dung gói tin (payload)."),
    ("Mục tiêu 2: Chống Firmware Drift", "Mô phỏng Firmware Drift có kiểm soát, đo mức tụt Macro-F1 của Baseline và đề xuất biến thể Robust-LGBM nhằm giảm thiểu suy giảm."),
    ("Mục tiêu 3: Lọc OOD & Web Demo", "Tích hợp Isolation Forest (OOD) để từ chối thiết bị lạ, giải thích mô hình bằng SHAP, kiểm chứng Ablation Study và xây dựng Web App Streamlit.")
]
for i, (ctitle, cbody) in enumerate(cards):
    left = Inches(0.7 + i * 4.05)
    box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(2.6), Inches(3.8), Inches(3.8))
    box.fill.solid(); box.fill.fore_color.rgb = CARD_BG; box.line.color.rgb = TEAL
    tb_c = s3.shapes.add_textbox(left + Inches(0.25), Inches(2.85), Inches(3.3), Inches(3.3))
    tf = tb_c.text_frame; tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = ctitle; p1.space_after = Pt(14)
    p1.font.name = "Arial"; p1.font.size = Pt(19); p1.font.bold = True; p1.font.color.rgb = TEAL
    p2 = tf.add_paragraph()
    p2.text = cbody
    p2.font.name = "Arial"; p2.font.size = Pt(16); p2.font.color.rgb = TEXT_DARK

# ==========================================================
# SLIDE 4: 3. PHƯƠNG PHÁP THỰC HIỆN
# ==========================================================
s4 = prs.slides.add_slide(blank_layout)
add_header(s4, "3. Phương pháp thực hiện", "DỮ LIỆU & KIẾN TRÚC MÔ HÌNH")

# Cột trái
box_l = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.4), Inches(5.85), Inches(5.4))
box_l.fill.solid(); box_l.fill.fore_color.rgb = BG_LIGHT; box_l.line.color.rgb = RGBColor(203, 213, 225)
tb_lh = s4.shapes.add_textbox(Inches(0.85), Inches(1.6), Inches(5.4), Inches(0.5))
p = tb_lh.text_frame.paragraphs[0]; p.text = "Dữ liệu & Tiền xử lý (Chống Leakage)"
p.font.name = "Arial"; p.font.size = Pt(20); p.font.bold = True; p.font.color.rgb = TEAL
add_bullets(s4, Inches(0.85), Inches(2.2), Inches(5.35), Inches(4.4), [
    ("Dataset:", "TON_IoT (train_test_network.csv, nguồn UNSW Canberra, CC BY 4.0)."),
    ("Toàn vẹn & Tái lập:", "Tính mã SHA256 (manifest.json), khóa thư viện (requirements.txt), xóa dòng trùng lặp."),
    ("Chống rò rỉ dữ liệu:", "Loại bỏ hoàn toàn src_ip, dst_ip, label, type khỏi tập đặc trưng."),
    ("Chia dữ liệu:", "6 thiết bị Known (chia phân tầng 80/20) + 2 thiết bị Unknown. Chạy 3 seeds cố định (42, 100, 2026).")
], font_size=16, space_after=14)

# Cột phải
box_r = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.85), Inches(1.4), Inches(5.85), Inches(5.4))
box_r.fill.solid(); box_r.fill.fore_color.rgb = BG_LIGHT; box_r.line.color.rgb = RGBColor(203, 213, 225)
tb_rh = s4.shapes.add_textbox(Inches(7.1), Inches(1.6), Inches(5.4), Inches(0.5))
p = tb_rh.text_frame.paragraphs[0]; p.text = "Mô hình Baseline & Cải tiến"
p.font.name = "Arial"; p.font.size = Pt(20); p.font.bold = True; p.font.color.rgb = TEAL
add_bullets(s4, Inches(7.1), Inches(2.2), Inches(5.35), Inches(4.4), [
    ("Baseline:", "LightGBM mặc định trên toàn bộ 13 đặc trưng luồng Zeek."),
    ("Robust-LGBM:", "Loại bỏ src_port nhạy cảm drift, chuẩn hóa RobustScaler, thêm 25% Drift Augmentation + class_weight='balanced'."),
    ("Phát hiện thiết bị lạ (OOD):", "Huấn luyện thêm Isolation Forest trên tập Known để lọc lưu lượng lạ."),
    ("Đánh giá & Demo:", "Bổ sung Ablation Study, Confusion Matrix, SHAP và Web App Streamlit.")
], font_size=16, space_after=14)

# ==========================================================
# SLIDE 5: 4. KẾT QUẢ 1 - HIỆU NĂNG & FIRMWARE DRIFT
# ==========================================================
s5 = prs.slides.add_slide(blank_layout)
add_header(s5, "4. Kết quả đạt được: Hiệu năng & Firmware Drift", "THỰC NGHIỆM 3 SEEDS (MEAN ± STD)")

rows_data = [
    ["Chỉ số (3 seeds)", "Baseline", "Robust-LGBM + OOD"],
    ["Macro-F1 (Gốc)", "0.940 ± 0.003", "0.841 ± 0.000"],
    ["Macro-F1 (Drift)", "0.287 ± 0.023", "0.809 ± 0.009"],
    ["Mức tụt (Δ F1)", "-0.653", "-0.032"],
    ["Unknown AUROC", "0.336 ± 0.005", "0.656 ± 0.007"],
    ["Train time (s)", "26.19 s", "35.78 s"],
    ["Latency (/1k flows)", "133.91 ms", "193.21 ms"]
]
table_shape = s5.shapes.add_table(len(rows_data), 3, Inches(0.6), Inches(1.5), Inches(5.7), Inches(4.3))
tbl = table_shape.table
tbl.columns[0].width = Inches(2.1)
tbl.columns[1].width = Inches(1.7)
tbl.columns[2].width = Inches(1.9)

for r_idx, row in enumerate(rows_data):
    for c_idx, val in enumerate(row):
        cell = tbl.cell(r_idx, c_idx)
        cell.text = val
        p = cell.text_frame.paragraphs[0]
        p.font.name = "Arial"
        p.font.size = Pt(13.5)
        if r_idx == 0:
            cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
            p.font.bold = True; p.font.color.rgb = WHITE
        else:
            cell.fill.solid(); cell.fill.fore_color.rgb = BG_LIGHT if r_idx % 2 == 1 else WHITE
            p.font.color.rgb = TEXT_DARK
            if r_idx in (2, 3, 4) and c_idx == 2:
                p.font.bold = True; p.font.color.rgb = TEAL
            if r_idx in (2, 3) and c_idx == 1:
                p.font.bold = True; p.font.color.rgb = RED

add_image_or_placeholder(s5, "fig1_drift_comparison.png", Inches(6.55), Inches(1.5), Inches(6.2), "[CHÈN fig1_drift_comparison.png]")

tb_note5 = s5.shapes.add_textbox(Inches(0.6), Inches(6.15), Inches(12.1), Inches(0.8))
tf = tb_note5.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Nhận xét: Baseline sập nặng khi có Firmware Drift (tụt 0.653), trong khi Robust-LGBM giữ vững 0.809 (giảm hơn 20 lần độ suy giảm)."
p.font.name = "Arial"; p.font.size = Pt(16); p.font.bold = True; p.font.color.rgb = TEAL

# ==========================================================
# SLIDE 6: 4. KẾT QUẢ 2 - THIẾT BỊ LẠ (OOD) & SHAP
# ==========================================================
s6 = prs.slides.add_slide(blank_layout)
add_header(s6, "4. Kết quả đạt được: Thiết bị lạ (OOD) & Giải thích SHAP", "NÂNG CẤP OOD & XAI")

add_image_or_placeholder(s6, "fig2_unknown_rejection_ood.png", Inches(0.6), Inches(1.45), Inches(5.9), "[CHÈN fig2_unknown_rejection_ood.png]")
add_image_or_placeholder(s6, "fig3_shap_explainability.png", Inches(6.8), Inches(1.45), Inches(5.9), "[CHÈN fig3_shap_explainability.png]")

tb_c6l = s6.shapes.add_textbox(Inches(0.6), Inches(5.45), Inches(5.9), Inches(1.4))
tf = tb_c6l.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "• Isolation Forest (OOD) đẩy Unknown-Device Rejection AUROC tăng gần gấp đôi: từ 0.336 (Baseline) lên 0.656, khắc phục lỗi quá tự tin."
p.font.name = "Arial"; p.font.size = Pt(15.5); p.font.color.rgb = TEXT_DARK

tb_c6r = s6.shapes.add_textbox(Inches(6.8), Inches(5.45), Inches(5.9), Inches(1.4))
tf = tb_c6r.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "• SHAP chỉ ra src_port đứng đầu ở Baseline (nguyên nhân sập khi đổi cổng). Toàn bộ Unit/Negative tests đạt ALL TESTS PASSED."
p.font.name = "Arial"; p.font.size = Pt(15.5); p.font.color.rgb = TEXT_DARK

# ==========================================================
# SLIDE 7: 4. PHÂN TÍCH LỖI & ABLATION STUDY
# ==========================================================
s7 = prs.slides.add_slide(blank_layout)
add_header(s7, "4. Phân tích lỗi (Confusion Matrix) & Ablation Study", "ĐÁNH GIÁ CHUYÊN SÂU")

add_image_or_placeholder(s7, "fig4_confusion_matrix.png", Inches(0.8), Inches(1.4), Inches(5.2), "[CHÈN fig4_confusion_matrix.png]")
add_image_or_placeholder(s7, "fig5_ablation_study.png", Inches(6.4), Inches(1.55), Inches(6.3), "[CHÈN fig5_ablation_study.png]")

tb_c7l = s7.shapes.add_textbox(Inches(0.6), Inches(5.8), Inches(5.6), Inches(1.2))
tf = tb_c7l.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "• Confusion Matrix trên tập Drift: phần lớn mẫu hội tụ trên đường chéo chính, phân tách ổn định 6 nhóm thiết bị."
p.font.name = "Arial"; p.font.size = Pt(15); p.font.color.rgb = TEXT_DARK

tb_c7r = s7.shapes.add_textbox(Inches(6.4), Inches(5.8), Inches(6.3), Inches(1.2))
tf = tb_c7r.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "• Ablation Study: việc loại bỏ src_port kết hợp Drift Augmentation đóng góp lớn nhất vào khả năng chống Firmware Drift."
p.font.name = "Arial"; p.font.size = Pt(15); p.font.color.rgb = TEXT_DARK

# ==========================================================
# SLIDE 8: 5. ỨNG DỤNG WEB APP DEMO (STREAMLIT)
# ==========================================================
s8 = prs.slides.add_slide(blank_layout)
add_header(s8, "5. Ứng dụng Web App Demo (Streamlit)", "TRIỂN KHAI & DEMO TRỰC TIẾP")

add_bullets(s8, Inches(0.6), Inches(1.6), Inches(5.3), Inches(5.0), [
    ("Mục đích:", "Đóng gói mô hình (model_bundle.joblib) thành giao diện web tương tác trực quan chạy tại localhost:8501."),
    ("Tab 1 – Mô phỏng Firmware Drift:", "Chọn mẫu luồng mạng, kéo thanh trượt cường độ nhiễu để so sánh trực tiếp Baseline và Robust-LGBM."),
    ("Tab 2 – Lọc Thiết bị lạ (OOD):", "Thử nghiệm luồng từ thiết bị lạ và chỉnh ngưỡng Anomaly Score để xem cảnh báo từ chối."),
    ("Tab 3 – Dashboard Tổng hợp:", "Hiển thị nhanh bảng chỉ số 3 seeds và toàn bộ 5 biểu đồ đánh giá.")
], font_size=16, space_after=16)

# Khung chờ bạn tự dán ảnh chụp màn hình Web App
box_demo = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.2), Inches(1.55), Inches(6.5), Inches(5.1))
box_demo.fill.solid(); box_demo.fill.fore_color.rgb = CARD_BG; box_demo.line.color.rgb = TEAL
tf = box_demo.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
p.text = "[XÓA KHUNG NÀY & DÁN ẢNH CHỤP MÀN HÌNH\nWEB APP STREAMLIT (Tab 1 hoặc Tab 2) VÀO ĐÂY]"
p.font.name = "Arial"; p.font.size = Pt(17); p.font.bold = True; p.font.color.rgb = TEAL

# ==========================================================
# SLIDE 9: 6. KẾT LUẬN & HƯỚNG PHÁT TRIỂN
# ==========================================================
s9 = prs.slides.add_slide(blank_layout)
add_header(s9, "6. Kết luận & Hướng phát triển", "TỔNG KẾT ĐỒ ÁN")

box_9l = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.45), Inches(5.85), Inches(4.7))
box_9l.fill.solid(); box_9l.fill.fore_color.rgb = BG_LIGHT; box_9l.line.color.rgb = TEAL
tb_9lh = s9.shapes.add_textbox(Inches(0.85), Inches(1.65), Inches(5.4), Inches(0.5))
p = tb_9lh.text_frame.paragraphs[0]; p.text = "Kết quả đạt được"
p.font.name = "Arial"; p.font.size = Pt(20); p.font.bold = True; p.font.color.rgb = TEAL
add_bullets(s9, Inches(0.85), Inches(2.25), Inches(5.35), Inches(3.8), [
    "Hoàn thiện pipeline tái lập đầy đủ (train_and_eval.py, manifest.json, requirements.txt).",
    "Giảm hơn 20 lần suy giảm do Firmware Drift (tụt 0.653 → 0.032).",
    "Tăng gần gấp đôi AUROC phát hiện thiết bị lạ (0.336 → 0.656) bằng Isolation Forest.",
    "Triển khai thành công Web App Streamlit phục vụ kiểm thử và demo trực tiếp."
], font_size=16, space_after=12)

box_9r = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.85), Inches(1.45), Inches(5.85), Inches(4.7))
box_9r.fill.solid(); box_9r.fill.fore_color.rgb = BG_LIGHT; box_9r.line.color.rgb = RGBColor(203, 213, 225)
tb_9rh = s9.shapes.add_textbox(Inches(7.1), Inches(1.65), Inches(5.4), Inches(0.5))
p = tb_9rh.text_frame.paragraphs[0]; p.text = "Hạn chế & Hướng phát triển"
p.font.name = "Arial"; p.font.size = Pt(20); p.font.bold = True; p.font.color.rgb = NAVY
add_bullets(s9, Inches(7.1), Inches(2.25), Inches(5.35), Inches(3.8), [
    "Chưa có dữ liệu chụp mạng PCAP thực tế trước/sau cập nhật firmware thật trên thiết bị vật lý.",
    "Thử nghiệm trích xuất luồng trực tiếp từ PCAP bằng công cụ Zeek trên môi trường Linux.",
    "Tích hợp phát hiện drift trực tuyến (ADWIN / KS-test) để tự động cảnh báo và huấn luyện lại."
], font_size=16, space_after=14)

tb_end = s9.shapes.add_textbox(Inches(0.6), Inches(6.45), Inches(12.1), Inches(0.6))
p = tb_end.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
p.text = "Cảm ơn thầy và các bạn đã lắng nghe! Mời chuyển sang phần Demo trực tiếp."
p.font.name = "Arial"; p.font.size = Pt(19); p.font.bold = True; p.font.color.rgb = TEAL

out_file = "11DHTHMT_1150080047_NguyenPhamDongDuong_CuoiKy.pptx"
prs.save(out_file)
printf("DA TAO THANH CONG: {out_file}")