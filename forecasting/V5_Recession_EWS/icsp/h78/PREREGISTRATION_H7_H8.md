# Tiền đăng ký — H7 (ít hơn 6 chỉ số) và H8 (nhiều hơn 12 chỉ số), ICSP v0.5.1

**Viết 2026-11-29, trước khi tạo câu trả lời nào.** Từ điển được cố định trước, theo kiến thức chuyên ngành.

## H7 — Nước cửa sông (USGS Hackberry Bay): 5 chỉ số, 1 mạng 5 tầng
- **Từ điển** `usgs_estuary@1`, theo thứ tự ưu tiên: oxy hòa tan < 6 mg/L; nhiệt độ > 30 °C; độ dẫn > 35 000 µS/cm; pH < 7.8; độ đục > 50 FNU.
- **Sự kiện:** thiếu oxy cấp tính, tức oxy hòa tan thấp nhất trong 12 giờ tới < 5 mg/L.
- **Mô hình bên gửi:** logistic (C = 0.2, chuẩn hóa) trên 5 chỉ số, Δoxy 6 giờ và 24 giờ, biên độ oxy 24 giờ, giờ trong ngày và ngày trong năm (sin/cos). Học trên dữ liệu **2024**, tình huống lấy từ **2025-01 trở đi**.
- **Dữ liệu J:** 12 giờ gần nhất của 5 chỉ số.

## H8 — Hồi sức tích cực (PhysioNet 2019): 18 chỉ số, 3 mạng 6 tầng
- **Từ điển** `icu_sepsis@1`:
  - mạng **sinh hiệu**: MAP, SBP, nhịp thở, nhịp tim, thân nhiệt, SpO2;
  - mạng **xét nghiệm tạng**: lactate, creatinine, tiểu cầu, bilirubin, bạch cầu, đường huyết;
  - mạng **khí máu – điện giải**: pH, HCO3, kiềm dư, PaCO2, FiO2, BUN.
  - Ngưỡng theo SIRS/qSOFA/SOFA.
- **Giá trị:** dùng giá trị đo gần nhất trong lần nằm viện (mang tiến), không mang quá 24 giờ. Chưa từng đo thì là **thiếu** (quy tắc v0.5.1).
- **Sự kiện:** SepsisLabel = 1 tại giờ T. Theo định nghĩa PhysioNet, nhãn này bật từ 6 giờ trước khi sepsis khởi phát.
- **Mô hình bên gửi:** logistic (C = 0.1) trên 18 chỉ số (giá trị thiếu thay bằng trung vị tập học), 18 cờ thiếu và số giờ nằm ICU. Học trên 1000 bệnh nhân đầu, tình huống lấy từ các bệnh nhân còn lại.
- **Dữ liệu J:** 6 giờ gần nhất của 18 chỉ số (null nếu thiếu).

## Chung cho cả hai
- **40 tình huống** mỗi thử nghiệm: 20 dương tính và 20 âm tính, chọn ngẫu nhiên (seed 707 cho H7, 808 cho H8).
- **Ba điều kiện,** mỗi điều kiện 2 người đọc mới, đáp án giấu:
  - J: JSON thường;
  - F: ICSP v0.5.1 đủ lớp;
  - H: ICSP v0.5.1 không có `body`.
- **Câu hỏi:**
  - **A1–A4:** đọc trạng thái (vượt ngưỡng hay không) của 4 chỉ số cụ thể.
  - **A5 (cấu trúc):**
    - H7: "có bao nhiêu chỉ số đang vượt ngưỡng".
    - H8: "mạng nào có nhiều chỉ số vượt ngưỡng nhất".
  - **C1:** xác suất sự kiện (0–100).
  - **D1:** hành động 0/1/2.
- **5 tiêu chí ĐẠT** giống H6:
  1. \|ΔC1\| của F nhỏ hơn J ít nhất 2 điểm % (so sau khi làm tròn 6 chữ số), **và** D1 trùng của F ≥ J;
  2. độ chính xác A1–A4 của F ≥ J − 0.01;
  3. độ chính xác A5 của F ≥ 0.95;
  4. Brier của F ≤ J + 0.01;
  5. thông điệp F ngắn hơn J.
