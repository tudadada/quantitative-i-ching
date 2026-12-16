# Tiền đăng ký — H4 với ICSP v0.4 (thêm hướng Tứ Tượng)

**Viết 2026-11-29, trước khi chạy người đọc cho v0.4.**

## Giả thuyết
Kết quả v0.3 cho thấy người đọc bám sát xác suất mô hình (Brier ≈ 0.20), trong khi người đọc JSON tự hiệu chỉnh được nhờ thấy xu hướng 24 tháng (Brier 0.165).

Thêm hướng (dir, pha Tứ Tượng) cho mỗi hào sẽ giúp người đọc ICSP hiệu chỉnh tương tự, mà thông điệp vẫn gọn.

## Định nghĩa (cố định trước)
- dir = dấu của Δμ trong 6 tháng, vùng chết ±0.05.
- Pha theo `SPEC_ICSP_v0.4.md`.
- Không đưa bảng rủi ro theo pha của V7 vào đặc tả: người đọc chỉ nhận định nghĩa, không nhận số liệu hiệu chỉnh.

## Ba điều kiện (2 người đọc mỗi điều kiện, người mới, đáp án giấu)
| Mã | Nội dung |
|---|---|
| J | JSON thường |
| F | ICSP v0.4 đủ lớp (có tên quẻ ở cuối) |
| P | ICSP v0.3 đủ lớp (lặp lại, để so v0.4 với v0.3 trong cùng đợt) |

## Tiêu chí
- **Chính:** F so với J theo đúng 5 tiêu chí của `PREREGISTRATION_H4.md`.
- **Phụ:**
  - Brier(F) < Brier(P) − 0.01 → hướng có giúp.
  - Nếu không thì ghi là hướng không giúp đủ.
- **Mô tả:** tương quan C1 với p mô hình; độ dài thông điệp.
