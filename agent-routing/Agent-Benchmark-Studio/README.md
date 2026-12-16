# Agent Benchmark Studio

Giao diện đo kiểm cục bộ cho một agent nghiên cứu theo phạm vi Project G v1.0 và 0621 đã duyệt. Không sửa ICSP hoặc các nguyên mẫu trước.

## Mở giao diện

Cần Python 3.10+ và NumPy. Từ thư mục giải nén chạy:

    python studio.py

Mở http://127.0.0.1:8767 trên cùng máy. Máy chủ chỉ lắng nghe trên loopback. Có thể dùng --port để chọn cổng khác. API key do người dùng nhập chỉ được dùng cho lần chạy và không xuất vào kết quả. Không chia sẻ URL qua Internet.

## Ba cách sử dụng

1. **Chạy mô phỏng** để xem lại 400 nhiệm vụ kiểm tra trước đây. Luật cố định trả lời đúng 365/400, mức 2 trả lời đúng 370/400. Chi phí mỗi câu đúng tương ứng 3,704 và 3,284 đơn vị công cụ mô phỏng. Không có token LLM trong dữ liệu này.
2. **Chạy đối chiếu trên LLM.** Tải bộ câu hỏi mẫu để xem lược đồ, sau đó đưa bộ câu hỏi có đáp án chấp nhận và các đoạn tài liệu. Nhập endpoint cùng model. Chương trình chạy mức 2 và luật cố định bằng cùng LLM, corpus, giới hạn lượt gọi và ngân sách công cụ. Mức 2 dùng bảng quyết định đã học từ mô phỏng. Chương trình gửi câu hỏi và đoạn truy xuất đến endpoint người dùng chọn. Có thể phát sinh chi phí API.
3. **Đối chiếu agent khác.** Chọn đúng bộ câu hỏi, tải mẫu kết quả của agent khác, chạy agent đó trên cùng câu hỏi và tài liệu, rồi điền answer, quotes, tokens, seconds, model_calls vào tệp mẫu. Trường quotes là đối tượng với ID đoạn làm khóa và trích đoạn nguyên văn làm giá trị. Nhập tệp khi chạy đối chiếu LLM. Hệ thống yêu cầu cùng dấu vân tay bộ câu hỏi và đủ ID, rồi tự chấm lại đáp án. Dấu vân tay đối chiếu tệp khai báo; nó không chứng thực agent khác thật sự đã dùng cùng corpus, mô hình hay ngân sách. Token, thời gian và lượt gọi của agent ngoài do bên chạy cung cấp.

Giới hạn lần chạy thật là 20 câu, tối đa 30 đoạn cho mỗi câu và 2.800 ký tự mỗi đoạn. Cùng đáp án hợp lệ được chuẩn hóa ký tự, dấu câu, chữ hoa và khoảng trắng. Độ đúng có trích yêu cầu khớp đáp án và có ít nhất một câu trích nguyên văn. Metric này không kiểm định câu trích có chứng minh lập luận. Chi phí công cụ là đơn vị thử nghiệm, tách khỏi API token. Nếu thiếu số token ở bất kỳ câu nào, số token mỗi câu đúng để trống. Thời gian quy mô nhỏ mang tính mô tả.

## Trạng thái kiểm tra

Đã xác minh trang HTTP, API mô phỏng, mẫu đối chiếu theo dấu vân tay và quá trình chấm bằng endpoint giả lập. demo-report.json chứa phép đo mô phỏng chạy từ giao diện. Chưa có phép thử trên endpoint LLM thật trong môi trường hiện tại.
