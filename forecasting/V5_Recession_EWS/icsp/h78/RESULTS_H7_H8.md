# Kết quả H7 (5 chỉ số) và H8 (18 chỉ số), ICSP v0.5.1 — 2026-11-29

## H7 — Nước cửa sông: 1 mạng 5 tầng (ít hơn 6 chỉ số)
| Nhóm | A1–A4 | A5 | Brier | AUC C1 | \|ΔC1\| | D1 trùng | Độ dài |
|---|---|---|---|---|---|---|---|
| J (JSON 12 giờ) | 1.00 | 1.00 | 0.298 | 0.627 | 23.6 điểm % | **1.000** | 778 |
| **F (ICSP)** | 1.00 | 1.00 | **0.200** | **0.816** | **0.25** | 0.975 | **598** |
| H (không body) | 1.00 | 1.00 | 0.203 | 0.821 | 8.5 | 0.975 | 376 |

Mô hình bên gửi: AUC 0.932, Brier 0.178.

**4/5, KHÔNG ĐẠT.**
- Tiêu chí 1 hỏng **chỉ vì D1**: F chọn khác nhau ở 1/40 ca, J không khác ở ca nào.
- Về xác suất, F nhất quán hơn J gần 100 lần (0.25 so với 23.6 điểm %).
- Brier và AUC của F tốt hơn J rõ rệt.

## H8 — Hồi sức tích cực: 3 mạng 6 tầng (18 chỉ số, có giá trị thiếu)
| Nhóm | A1–A4 | A5 | Brier | AUC C1 | \|ΔC1\| | D1 trùng | Độ dài |
|---|---|---|---|---|---|---|---|
| **J (JSON 6 giờ)** | 1.00 | 1.00 | **0.285** | **0.728** | **2.9** | **0.900** | **1092** |
| F (ICSP) | 1.00 | 1.00 | 0.457 | 0.542 | 24.0 | 0.875 | 1754 |
| H (không body) | 1.00 | 1.00 | 0.636 | 0.343 | 3.1 | 0.900 | 993 |

Mô hình bên gửi: AUC 0.730, Brier 0.454. Xác suất trung bình chỉ 0.037, trong khi một nửa số ca là sepsis.

**2/5, KHÔNG ĐẠT.** Chỉ đạt tiêu chí 2 và 3: đọc đúng 100%, kể cả các ô "không rõ" do thiếu số liệu.

## Diễn giải
1. **Ít chỉ số, mô hình bên gửi tốt (H7):** ICSP hoạt động rất tốt. Người đọc nhất quán gần như tuyệt đối, và đoán tốt hơn người đọc JSON. Người đọc JSON tự suy diễn từ chuỗi số rồi lệch nhau rất nhiều.
2. **Nhiều chỉ số, dữ liệu thưa, mô hình bên gửi lệch chuẩn (H8):** ICSP thất bại.
   - **Mã hóa ngưỡng làm mất tín hiệu.** Bản chỉ có mã (H) có AUC 0.34, tức là *ngược chiều*: trong mẫu này, số chỉ số vượt ngưỡng SIRS/SOFA không tách được ca sepsis khỏi ca không sepsis.
   - **Khi mô hình bên gửi lệch chuẩn, người đọc ICSP lúng túng.** Họ không bám theo mô hình được, mà tín hiệu trạng thái lại yếu. Hai người đọc F lệch nhau tới 24 điểm % (0.135 so với 0.282 trung bình). Người đọc JSON tự dựa vào xu hướng 6 giờ nên đoán tốt hơn.
   - **ICSP dài hơn JSON** (1754 so với 1092 ký tự): 18 chỉ số × 4 trường, cộng cấu trúc 3 mạng, tốn hơn chuỗi 6 giờ có nhiều ô trống.
3. **Quy tắc giá trị thiếu (v0.5.1) hoạt động đúng:** 100% câu hỏi có đáp án "không rõ" được trả lời đúng.
