# Kiểm định chuyển giao bộ điều phối sang HotpotQA

Project G v1.0. Pha tiếp theo theo phạm vi đã duyệt. Chạy ngoại tuyến phần tra cứu, dùng cùng bộ tài liệu và cùng một endpoint LLM cho ba bộ điều phối. Giữ nguyên ICSP và các phiên bản Kinh Dịch Định Lượng hiện có.

## Thiết kế chốt trước

- Dữ liệu chính thức là [HotpotQA distractor development](https://hotpotqa.github.io/). Chọn 100 câu theo seed 621 sau khi sắp ID; giữ nguyên các chính sách điều phối học trên mô phỏng. Đây là phép kiểm định chuyển giao, nên kết quả gắn với cách ánh xạ tín hiệu sang môi trường tài liệu thật.
- Một bộ xếp hạng từ vựng chung chọn đoạn đầu tiên. Mỗi thao tác tra cứu làm lộ thêm một đoạn. Thao tác kiểm chứng lấy thêm tối đa hai đoạn và chạy phép kiểm tra trích dẫn trên lượt trả lời kế tiếp. Kiểm tra này xác nhận trích dẫn hợp lệ và có chứa cụm đáp án, chưa xác nhận quan hệ suy luận. Cờ thiếu nguồn mạnh dùng số đoạn quan sát và sự hiện diện của trích dẫn hợp lệ như đại diện. Cờ lỗi công cụ luôn tắt trong bộ truy xuất cục bộ; phép thử này không đo phục hồi lỗi.
- LLM nhận câu hỏi và các đoạn đang thấy. Đáp án chuẩn và nhãn đoạn hỗ trợ chỉ dùng khi chấm. Dùng cùng model, nhiệt độ 0, giới hạn đầu ra và ngân sách 5 đơn vị tra cứu/xác minh cho cả ba. Xoay thứ tự chạy để giảm ảnh hưởng theo thời gian. Ngân sách đơn vị công cụ không đồng nhất với ngân sách token thực tế, vì lượng ngữ cảnh khác nhau.
- Báo EM, F1, độ bao phủ tài liệu hỗ trợ, lượt gọi LLM, token do endpoint trả về và thời gian gọi LLM. Báo khoảng bootstrap ghép cặp 95% trên cùng câu hỏi. Ưu thế thuyết phục cần tăng EM hoặc giảm token ở mức EM tương đương, đặc biệt khi so với Markov tiên nghiệm đều. Kết quả là thử nghiệm trên bộ phát triển công khai, có thể bị ảnh hưởng nếu mô hình đã gặp bộ dữ liệu khi huấn luyện.

## Chạy

Tải [tệp development distractor](https://hotpotqa.github.io/hotpot_dev_distractor_v1.json) và chuẩn bị Python có NumPy. Chỉ định endpoint tương thích OpenAI và tên model. Nếu endpoint cần khóa, đặt AGENT_BENCH_API_KEY trong môi trường.

    python hotpot_bench.py hotpot_dev_distractor_v1.json --base-url http://127.0.0.1:11434/v1 --model MODEL --output results

episodes.jsonl lưu dấu vết từng lượt và được ghi liên tục. Dùng thư mục đầu ra mới cho lần chạy mới. Nếu endpoint không trả token, trường token bỏ trống.

## Tình trạng

Máy kiểm tra chưa có endpoint phản hồi và không tải được bộ dữ liệu chính thức từ dòng lệnh. Chỉ kiểm tra đường chạy bằng đáp án và phản hồi HTTP giả lập. Không có điểm HotpotQA, token hoặc thời gian LLM thật để báo cáo.

## Kiểm toán trước khi gọi LLM

Ngày 12/12/2026, đối chiếu cả 384 ô trong bảng quyết định (64 trạng thái × 6 mức ngân sách). Hai chính sách học được khác nhau ở 2 ô, cùng là trạng thái 62, khi ngân sách còn 1 hoặc 2. Markov đều tiếp tục tra cứu, Markov một hào trả lời. Cờ công cụ bị chặn bật ở cả hai ô.

Bộ chạy HotpotQA khởi tạo cờ bị chặn là false. Truy xuất cục bộ không có nhánh nào chuyển cờ sang true, nên tất cả quyết định thuộc 192 ô có công cụ không bị chặn. Hai chính sách giống nhau ở toàn bộ 192 ô. Với cùng phản hồi LLM ở mỗi bước, chúng sẽ thực hiện cùng chuỗi hành động và dùng cùng ngân sách công cụ. Sai lệch giữa các lần gọi LLM riêng lẻ có thể phát sinh từ dịch vụ, không quy được cho tiên nghiệm biến một hào.

Do đó thiết kế hiện tại đo được chênh lệch giữa luật cố định và điều phối học được, nhưng không nhận diện được tác động riêng của biến một hào. Không cần gọi LLM để xác nhận kết luận về bảng quyết định này. Chưa chạy HotpotQA thật. Để xây phép thử có sức phân biệt, chốt trước các kịch bản lỗi nhất thời, công cụ bị chặn, khôi phục và chi phí. Kiểm tra lại bảng quyết định trước khi gọi LLM. Nếu huấn luyện lại, cả hai chính sách phải dùng chung nhật ký huấn luyện và một tập kiểm tra tách biệt.

Tái lập kiểm toán bằng python audit_policies.py. Bảng kiểm toán đầy đủ các điểm khác nằm trong policy-audit.json.
