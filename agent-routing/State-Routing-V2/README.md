# Bộ điều phối theo trạng thái — bản mở rộng

Project G v1.0 ngày 09/12/2026. Thử nghiệm độc lập cho một agent nghiên cứu tài liệu trong phạm vi 0621 đã duyệt. ICSP và các phiên bản Kinh Dịch Định Lượng hiện có được giữ nguyên.

## Dùng mô-đun

StateRouter nhận bảng đếm chuyển trạng thái và tỷ lệ trả lời đúng theo trạng thái, lập bảng điểm một lần, rồi trả hành động và điểm lợi ích kỳ vọng của từng phương án hợp ngân sách. Sáu tín hiệu theo thứ tự bit thấp đến cao là thiếu bằng chứng, mâu thuẫn, chưa xác minh, công cụ bị chặn, vừa không tiến triển, và thiếu nguồn chính. Ngân sách nguyên từ 0 đến 5 được theo dõi riêng. Điểm lợi ích là độ đúng kỳ vọng trừ 0,06 lần đơn vị chi phí.

    from pilot import train
    from router import StateRouter

    counts, answer_rates = train()
    router = StateRouter(counts, answer_rates)
    decision = router.decide(state=62, budget=2)

Có thể truyền planning_depth=1 để chọn bước kế tiếp với giả định trả lời ngay sau bước đó. Giá trị mặc định xét các chuỗi hành động vừa ngân sách và so với phương án trả lời ngay. Chi phí đang là đơn vị thử nghiệm, đổi sang token cần học/đo lại chi phí và kiểm định riêng.

## Kết quả

| Phương án | Đúng / 1.200 | Chi phí trung bình | Chi phí mỗi câu đúng |
|---|---:|---:|---:|
| Luật cố định | 1.028 (85,67%) | 3,733 | 4,358 |
| Theo trạng thái, xét một bước | 915 (76,25%) | 1,894 | 2,484 |
| Theo trạng thái, lập kế hoạch nhiều bước | 1.100 (91,67%) | 3,143 | 3,428 |

So với luật, lập kế hoạch nhiều bước tăng 6,0 điểm phần trăm độ đúng và giảm 21,3% chi phí mỗi câu đúng. So với xét một bước, độ đúng tăng 15,42 điểm phần trăm và chi phí trung bình tăng 1,25 đơn vị. Điểm lợi ích chênh +0,0793, khoảng bootstrap ghép cặp 95% [+0,0614; +0,0970], đạt tiêu chí mô phỏng đã chốt. Khi công cụ hay bị chặn, độ đúng là 90,75% cho nhiều bước, 83% cho luật và 64,25% cho một bước.

Ba kịch bản là mô phỏng có kiểm soát. Chi phí là đơn vị quy ước. Hàm điểm phụ thuộc trọng số chi phí 0,06 và kết quả không cho biết mức tiết kiệm token hoặc chi phí API thật. Tập cơ sở gồm 400 tác vụ đã dùng ở nguyên mẫu, được giữ để kiểm tra tái lập. Hai tập tình huống còn lại mới trong lần chạy này. Các chính sách học giống nhau về dữ liệu huấn luyện, xác suất trả lời đúng và bảng chuyển trạng thái.

## Tái lập

Python 3.10+ và NumPy.

    python benchmark.py --output results

PROTOCOL.md ghi thiết kế trước thực nghiệm. results/episodes.jsonl lưu cả điểm từng hành động hợp lệ cho các bộ điều phối học được. Lần kiểm định tiếp theo nên dùng cùng LLM và tập tài liệu thật có ca công cụ tạm thời bị chặn được gắn nhãn, rồi đối chiếu token, thời gian và độ đúng. Không dùng ngưỡng chi phí mô phỏng như chi phí API.
