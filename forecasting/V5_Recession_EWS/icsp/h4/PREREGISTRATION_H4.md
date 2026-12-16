# Tiền đăng ký — H4: ICSP làm ngôn ngữ chuyển giao giữa các AI

**Viết 2026-11-27, trước khi có câu trả lời nào.**

## Câu hỏi
Agent A gửi trạng thái kinh tế cho Agent B để B ra quyết định. Nếu A gửi bằng **ICSP v0.1** thay vì **JSON số liệu thông thường**, thì các Agent B khác nhau có (1) **nhất quán với nhau hơn**, (2) đúng ít nhất bằng, (3) không mất thông tin, (4) với thông điệp gọn hơn không?

## Ba điều kiện (đều là JSON, đều kèm xác suất của mô hình đường cong lợi suất)
| Mã | Nội dung thông điệp |
|---|---|
| **J** | JSON thông thường: chuỗi 24 tháng gần nhất của 6 biến FRED gốc |
| **F** | ICSP đủ lớp: header + body.axes + body.levels (UNRATE, FEDFUNDS, T10Y2Y, BAA10YM hiện tại) |
| **H** | ICSP chỉ header |

## Tình huống, câu hỏi, đáp án
Dùng lại **40 tình huống và đáp án của H3** (`h3/cases/answer_key.json`).
Câu hỏi: A1–A6, B1–B2, C1 như H3, cộng thêm:
- **D1:** Hành động khuyến nghị cho quỹ: 0 = giữ nguyên, 1 = tăng phòng thủ, 2 = phòng thủ tối đa.

## Người đọc (Agent B)
6 phiên agent-X độc lập, mỗi điều kiện 2 phiên. Mỗi phiên chỉ thấy **một** điều kiện, đủ 40 tình huống, thứ tự xáo trộn riêng; không chạy code.

## Chỉ số
- **Nhất quán (chính):** giữa 2 người đọc cùng điều kiện, tính trung bình |ΔC1| (điểm %) và tỉ lệ trùng D1.
- **Đúng:** độ chính xác nhóm A; Brier và AUC của C1.
- **Thông tin:** độ chính xác nhóm B.
- **Gọn:** số ký tự thông điệp trung bình.

## Quy tắc quyết định cho ICSP đủ lớp (F) so với J
F **ĐẠT** nếu đồng thời:
1. |ΔC1| trung bình của F nhỏ hơn J ít nhất 2 điểm %, **và** tỉ lệ trùng D1 của F ≥ J;
2. độ chính xác nhóm A của F ≥ J − 1 điểm %;
3. độ chính xác nhóm B của F ≥ 95%;
4. Brier của F ≤ J + 0.01;
5. thông điệp F ngắn hơn J.

H (chỉ header) được báo cáo để so sánh, không có quy tắc đạt riêng.
Kết quả âm được báo cáo đầy đủ.
