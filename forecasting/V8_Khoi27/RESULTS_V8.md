# Kết quả V8 — Khối 3×3×3 (−1/0/+1), gom trục theo tương quan nhỏ nhất (2026-11-27, đúng tiền đăng ký)

## AUC
| Giao thức | Đường cong | L12 | Khối 64 (V7) | **Khối 27** | L12+Khối 27 | Đường cong+Khối 27 |
|---|---|---|---|---|---|---|
| **Chính** 1972–2025 | **0.873** | 0.708 | 0.696 | 0.689 | 0.697 | 0.790 |
| LORO | **0.839** | 0.651 | 0.667 | 0.548 | 0.592 | 0.728 |
| V5 1990–2025 | 0.830 | 0.839 | 0.729 | 0.685 | 0.830 | 0.828 |

## Kết luận theo tiêu chí: cả 3 giả thuyết KHÔNG ĐẠT
- **H8a (Khối 27 > Khối 64):** thua ở cả 3 giao thức.
- **H8b (thêm vào L12):** thua ở cả 3 giao thức.
- **H8c (thêm vào đường cong):** **làm đường cong kém đi** ở giao thức chính (Δ −0.083, CI95 [−0.170; −0.006]).

## Khám phá thêm (không thuộc tiền đăng ký)
1. **Quy tắc gom theo tương quan không ổn định.**
   - Trên dữ liệu trước 1972 nó chọn cách ghép tốt (xếp hạng 2 trong V7).
   - Khi có thêm dữ liệu, nó quay về ghép "đường cong + Fed" (52/98 lần), tức là đúng cách ghép kém của V7.
2. **Kiểm tra lỗi thiết kế "mã hóa mục tiêu không chéo".**
   - Rủi ro theo ô (r̂) được tính trên chính nhãn huấn luyện, nên có thể khiến mô hình quá tin vào nó.
   - Chạy lại với r̂ tính chéo theo 5 khối thời gian (`explore_crossfit.py`): khối đơn lẻ còn **kém hơn** (0.53–0.65).
   - Vậy điểm yếu nằm ở bản thân cách mã hóa khối, không phải ở lỗi này.

## Diễn giải
Chia mỗi trục thành 3 mức (hay 2 hoặc 4 mức) làm **mất độ chi tiết** của các chỉ báo liên tục, đặc biệt là đường cong lợi suất. Trong cảnh báo suy thoái, độ chi tiết đó chứa phần lớn thông tin dự báo. Đây là giới hạn cấu trúc chung của V6, V7 và V8, không do cách gán hào hay cách ghép trục.
