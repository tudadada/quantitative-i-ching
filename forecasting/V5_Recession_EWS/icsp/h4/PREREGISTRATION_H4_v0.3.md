# Tiền đăng ký — H4 lặp lại với ICSP v0.3

**Viết 2026-11-29, trước khi chạy người đọc cho v0.3.**

## Giả thuyết
Ở v0.2, người đọc ICSP ước lượng xác suất kém hơn JSON thường (Brier 0.224 so với 0.151). Giả thuyết: **tên quẻ kéo lệch phán đoán.**

v0.3 đưa lớp quyết định (xác suất mô hình, số hào, hướng) lên đầu, và dời tên quẻ xuống cuối làm nhãn tham khảo.

## Chẩn đoán trước khi chạy (từ dữ liệu v0.2, đã có)
- Brier của chính mô hình đường cong = 0.186.
- Người đọc J đạt 0.151, tức là *tốt hơn mô hình*, nhờ có chuỗi 24 tháng số liệu gốc.
- Người đọc F (v0.2) đạt 0.224, kém mô hình. Tương quan giữa C1 và p: J 0.74, F 0.61, H 0.76.

Như vậy có **hai** khả năng: (a) tên quẻ kéo lệch; (b) J có lợi thế nhờ lịch sử 24 tháng mà ICSP không mang. Thử nghiệm này tách riêng được khả năng (a).

## Ba điều kiện (2 người đọc mỗi điều kiện, người mới, đáp án giấu)
| Mã | Nội dung |
|---|---|
| J | JSON thường (như cũ) |
| F | ICSP v0.3 đủ lớp, **có** khối `label` ở cuối |
| N | ICSP v0.3 đủ lớp, **không có** `label` (bỏ hẳn tên quẻ) |

- Kèm đặc tả: v0.1 + v0.2 + v0.3 + thẻ registry.
- Riêng N được thêm một dòng cho biết khối `label` không có mặt trong bộ đề này.

## Tiêu chí
- **Chính:** F so với J theo đúng **5 tiêu chí** của `PREREGISTRATION_H4.md`.
- **Phụ (kiểm giả thuyết tên quẻ):**
  - Brier(N) < Brier(F) − 0.01 → tên quẻ có gây hại.
  - |Brier(N) − Brier(F)| ≤ 0.01 → tên quẻ không phải nguyên nhân.
- **Mô tả:** tương quan C1 với p của mô hình; Brier so với Brier của chính mô hình (0.186).
