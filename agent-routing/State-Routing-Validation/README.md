# Kiểm định biểu diễn trạng thái cho MVP điều phối agent

Tiếp tục mức 2 theo Project G v1.0 và phạm vi 0621 đã duyệt. Agent nghiên cứu mô phỏng, mã MVP gốc giữ nguyên. Không sử dụng quy tắc ưu tiên biến quẻ.

## Kết quả trên 1.800 tác vụ mô phỏng chưa dùng để huấn luyện hoặc chọn cấu hình

| Biểu diễn | Câu đúng | Chi phí mỗi câu đúng |
|---|---:|---:|
| Luật cố định | 1.549 (86,06%) | 4,289 |
| Sáu tín hiệu, tối đa 64 trạng thái | 1.658 (92,11%) | 3,353 |
| Ba tín hiệu, tối đa 8 trạng thái | 1.666 (92,56%) | 3,359 |

Hai bộ học dùng cùng nhật ký mô phỏng, bộ lập kế hoạch và ngân sách. Hệ số đánh đổi chi phí được chọn riêng trên tập xác thực có 900 tác vụ. Sáu cờ chọn 0,06, ba cờ chọn 0,02. Điểm đánh giá chung là độ đúng trừ 0,06 nhân số đơn vị chi phí. Chênh điểm sáu cờ trừ ba cờ là −0,00321, khoảng bootstrap ghép cặp 95% [−0,00941; +0,00300]. Chưa có bằng chứng cho ưu thế của 64 ô, và phép thử chưa chứng minh tương đương theo một biên định trước. Giảm số ô lý thuyết không đồng nghĩa với giảm token hoặc thời gian trên LLM thật.

Ba cờ giữ lại là thiếu bằng chứng, chưa xác minh và công cụ bị chặn. Phân tích bỏ từng cờ cho thấy bỏ cờ công cụ bị chặn làm độ đúng từ 92,11% xuống 75,72%. Đây là quan sát mô tả trong mô phỏng có kịch bản lỗi được tạo chủ động. Chưa suy rộng mức ảnh hưởng sang hệ thống thật.

Quyết định bàn giao: giữ mặc định hiện có và cung cấp bản gọn làm đối chứng. Trên agent thật, cần đo thêm độ đúng, dẫn nguồn, chi phí mỗi câu đúng, token ghi nhận và độ trễ.

## Tái lập

    python validate.py --output results

PROTOCOL.md là thiết kế chốt trước. results/summary.json có lưới cấu hình trên tập xác thực và kết quả kiểm tra. results/task_results.csv có kết quả từng nhiệm vụ.

compact_policy.json và compact_policy.py cung cấp cấu hình gọn đã chốt từ xác thực. Dùng CompactPolicy(path) thay cho StateRouter trong hàm run của MVP khi so sánh. Cả hai nhận cùng mã trạng thái 0–63 và ngân sách 0–5. Bản gọn trả hành động đã chốt. Bảng xuất không chứa các điểm lợi ích của từng phương án, nên các trường điểm trong nhật ký để trống.
