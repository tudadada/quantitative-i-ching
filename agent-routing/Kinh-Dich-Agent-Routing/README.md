# Điều phối agent nghiên cứu với 64 trạng thái

Thử nghiệm độc lập theo Project G v1.0 ngày 09/12/2026. Phạm vi của lần chạy là một agent nghiên cứu ngoại tuyến, tài liệu và công cụ mô phỏng. Các dự án ICSP và Kinh Dịch Định Lượng hiện có được giữ nguyên. Chưa tìm thấy PROJECT_BRIEF.md hoặc WORK_LOG.md trong hai thư mục dự án.

## Thiết kế

Sáu hào quan sát việc thiếu bằng chứng, mâu thuẫn giữa tài liệu, chưa xác minh độc lập, công cụ bị chặn, thao tác vừa qua không tiến triển, và thiếu nguồn chính. Agent có thể tra cứu, xác minh, khôi phục công cụ hoặc trả lời. Số đơn vị chi phí còn lại được theo dõi riêng. Bộ điều phối học xác suất chuyển trạng thái cho mỗi hành động và chọn theo độ đúng kỳ vọng trừ chi phí. Hai bản học máy khác nhau ở cách phân 0,30 trọng số tiên nghiệm ngoài đường chéo. Một bản chia đều cho 63 trạng thái, bản còn lại chia cho sáu trạng thái khác một hào. Dữ liệu quan sát có thể chứa chuyển tiếp nhiều hào.

## Kết quả

| Bộ điều phối | Câu đúng | Chi phí trung bình mỗi câu | Chi phí mỗi câu đúng |
|---|---:|---:|---:|
| Luật cố định | 365/400 | 3,3800 | 3,7041 |
| Markov tiên nghiệm đều | 370/400 | 3,0375 | 3,2838 |
| Markov ưu tiên biến một hào | 370/400 | 3,0375 | 3,2838 |

Hai bộ điều phối học được cho cùng độ đúng và chi phí. Mô hình ưu tiên một hào tăng điểm lợi ích 0,03305 so với luật, khoảng bootstrap ghép cặp 95% [0,00220; 0,06480]. Chênh lệch so với tiên nghiệm đều bằng 0, với khoảng [0; 0] trên các nhiệm vụ này. Tiêu chí thắng cả hai đối chứng không đạt.

Kết quả ủng hộ thử nghiệm tiếp về điều phối học từ trạng thái. Chưa có bằng chứng cho ưu thế riêng của biến một hào. Mô phỏng dùng công cụ trả các bản ghi tổng hợp và kiểm tra đáp án bằng khớp chính xác. Chi phí là đơn vị quy ước. Một số cờ trạng thái phụ thuộc nhau, và các mô hình Markov là xấp xỉ vì cờ có thể bỏ sót yếu tố lịch sử. Tác động trên LLM, token, độ trễ và agent nhiều bước còn chưa đo.

Bước kiểm định sau khi xác định được tập câu hỏi công khai phù hợp là dùng chung một LLM và công cụ đọc tài liệu thật cho cả ba bộ điều phối. Cần khóa câu hỏi kiểm tra, tách theo chủ đề hoặc bộ tài liệu và dùng cùng ngân sách thực tế.

## Tái lập

Từ thư mục giải nén, dùng Python có NumPy.

    python pilot.py --output results

PROTOCOL.md ghi thiết kế chốt trước. results/episodes.csv có chi phí, độ đúng và dấu vết hành động mỗi nhiệm vụ. results/summary.json có kết quả tổng hợp.
