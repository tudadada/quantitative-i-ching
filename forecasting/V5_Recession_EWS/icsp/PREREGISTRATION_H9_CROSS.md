# Tiền đăng ký Mở rộng — H9-Cross: Đối chứng đa mô hình (`flash`, `flash_lite`) và Định dạng phẳng (`CSV`)

**Khóa cố định trước khi sinh đề `C` hoặc chạy bất kỳ subagent `flash` / `flash_lite` nào.**

## 1. Câu hỏi nghiên cứu (từ Khuyến nghị 3 của thẩm định)
1. **So với định dạng phẳng gọn hơn JSON (`C` = CSV chuỗi thời gian thô):** Lợi thế độ gọn và tính nhất quán của `ICSP v0.6` (`F`, `T1+T2`) còn giữ được bao nhiêu khi đối thủ không còn là JSON lồng nhiều ngoặc (`J`) mà là bảng `CSV` tối giản?
2. **Trên các mô hình nhẹ / nhỏ hơn (`flash`, `flash_lite`):** Khi độ chính xác đọc bảng số thô của mô hình giảm xuống, việc `ICSP` khóa sẵn ngưỡng nguy hiểm và bảng hành động bằng code tất định (`state`, `margin`, `action_band`) có giúp `F` vượt trội `J` và `C` rõ rệt hơn trên `A1–A5`, `|ΔC1|`, `D1_agree` và `Brier` hay không?

## 2. Điều kiện `C` (CSV phẳng — trên đúng 40 tình huống của H9a và H9b)
- Gồm header mô hình gửi (`model: ..., p=...`), dòng đơn vị (nếu có ở `water`), và bảng CSV 12 giờ (`water`) hoặc 6 giờ (`sepsis`) với `""` cho giá trị thiếu.
- Không thêm bất kỳ ngưỡng hay trạng thái dẫn xuất nào — giữ nguyên 100% thông tin thô như `J`, chỉ tối ưu cú pháp truyền tin sang CSV.

## 3. Tiêu chí đánh giá
Áp dụng đồng thời 5 tiêu chí của [PREREGISTRATION_H9.md](PREREGISTRATION_H9.md) cho cả cặp **`F vs J`** lẫn **`F vs C`** (và **`T1+T2 vs C`**) trên từng họ mô hình (`inherit`, `flash`, `flash_lite`).
- Ghi nhận trung thực mọi trường hợp mô hình nhỏ gặp lỗi định dạng JSON đầu ra, bỏ sót tình huống, hoặc đọc sai ngưỡng.
