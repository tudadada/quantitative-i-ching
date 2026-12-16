# Kinh Dịch định lượng — Khối 64 quẻ cùng hoạt động
Bản cơ sở 1.0 · 13/12/2026 · Đặc tả mô phỏng

## Trạng thái và liên kết
Mỗi quẻ là một nút có sáu hào nhị phân. Hai nút liên kết khi khác đúng một hào. Mỗi nút có sáu láng giềng. Có thể đặt 64 nút vào khối 4 × 4 × 4 bằng ba cặp hào (1,2), (3,4), (5,6). Tọa độ dùng để hiển thị. Đường truyền được xác định bằng phép biến hào.

## Quy tắc cơ sở
Ở nhịp t, quẻ i có mức hoạt động sᵢ(t) ≥ 0. Toàn bộ 64 giá trị ban đầu là đầu vào. Mỗi nhịp, quẻ i giữ 70% và truyền 5% mức hiện tại tới từng láng giềng. Tác động riêng từ i sang j bằng 0,05 sᵢ(t) nếu hai quẻ liên kết, bằng 0 trong các trường hợp còn lại. Tổng sức ảnh hưởng phát ra của i trong nhịp bằng 0,30 sᵢ(t).

Tất cả các quẻ cập nhật đồng thời từ trạng thái cũ:

$$s_j(t+1)=0{,}70s_j(t)+0{,}05\sum_{i\sim j}s_i(t).$$

## Mốc kiểm tra
Nếu chỉ Khôn có mức ban đầu bằng 1, sau một nhịp Khôn còn 0,70, sáu láng giềng nhận 0,05 mỗi quẻ, 57 quẻ còn lại bằng 0. Tổng mức hoạt động được bảo toàn vì 0,70 + 6 × 0,05 = 1. Do mạng liên thông, liên kết đối xứng và mỗi nút giữ một phần dương, khi chạy lâu với hệ số cố định, mức hoạt động mỗi quẻ tiến tới tổng ban đầu chia 64.

## Phạm vi
Bản này diễn giải ma trận chuyển cơ sở của V6 trên trạng thái toàn khối. Kết quả đối chiếu 384/384 trước đây áp dụng cho các trường hợp biến một hào. Cách xác định 64 giá trị đầu vào từ dữ liệu thực và tiêu chí đánh giá dự báo còn mở. Các biến thể có kích thích bên ngoài hoặc trọng số riêng từng đường cần được lưu thành phiên bản khác.