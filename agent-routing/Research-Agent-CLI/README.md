# Research Agent — hỏi đáp có dẫn chứng và ngân sách

MVP độc lập cho một agent nghiên cứu tài liệu, theo Project G v1.0 và phạm vi 0621 đã duyệt. Chế độ planner dùng mức 2, giữ chính sách luật cố định để đối chiếu. ICSP và các bản nghiên cứu trước giữ nguyên.

## Chức năng

- Đọc tệp Markdown và TXT từ một thư mục, truy xuất từng đoạn liên quan theo từ khóa.
- Khi có thêm bằng chứng, bộ điều phối quyết định tìm tiếp, xác minh hoặc trả lời trên ngân sách công cụ còn lại. Có thể chuyển sang đối chứng rules.
- LLM trả đáp án ngắn kèm câu trích nguyên văn và mã đoạn. Chương trình kiểm tra mã đoạn đã được cung cấp và câu trích có trong đoạn. Nếu không có đáp án với trích dẫn hợp lệ, in trạng thái insufficient_evidence. Kiểm tra trích nguyên văn chưa xác nhận trích đoạn hỗ trợ tất cả các suy luận.
- Giới hạn độc lập số đơn vị công cụ, số lượt gọi LLM và số token đầu ra mỗi lượt. Kết quả JSON có tổng token nếu endpoint cung cấp, thời gian, lỗi, trích dẫn và đường đi của bộ điều phối. Token đầu vào không có giới hạn tuyệt đối; mỗi đoạn giới hạn 2.800 ký tự. Không quy đổi đơn vị công cụ thành tiền API.

## Chạy

Cần Python 3.10+, NumPy và một endpoint chat completions tương thích. Chạy từ thư mục giải nén.

    python -m state_routing.cli --documents PATH --question "Câu hỏi cần kiểm tra" --base-url http://127.0.0.1:11434/v1 --model MODEL --strategy planner --tool-budget 5 --max-calls 3

Chọn --strategy rules để chạy đối chứng. Có thể cài bằng python -m pip install . và dùng lệnh research-agent. Nếu endpoint yêu cầu khóa, truyền qua biến môi trường ROUTER_LLM_API_KEY. Endpoint nhận câu hỏi và những đoạn tài liệu được truy xuất. Chọn endpoint cục bộ nếu muốn giữ tài liệu trên máy.

## Xác minh và giới hạn

Thử qua phản hồi HTTP giả lập với một tài liệu. Hai chế độ đều trả đúng đáp án, giữ trích dẫn thật, loại mã nguồn bịa, tôn trọng giới hạn một lượt gọi và ghi đúng 37 token do phản hồi giả lập báo. Planner dùng 2 đơn vị công cụ trong khi rules dùng 4 ở ví dụ này. Đây là kiểm tra chức năng trên một ca. Chưa chạy kiểm định với LLM thật và chưa có số liệu tiết kiệm token hoặc chi phí thực tế.

Bộ lập kế hoạch vẫn dùng xác suất chuyển học từ mô phỏng. Bộ đọc hiện chỉ đọc một thư mục và dùng đối chiếu từ khóa. Để kiểm định ngoài mẫu, chạy cả hai chế độ trên cùng một corpus có đáp án chuẩn, cùng model, cùng hạn mức và chấm độ đúng, chất lượng dẫn chứng, token và độ trễ.
