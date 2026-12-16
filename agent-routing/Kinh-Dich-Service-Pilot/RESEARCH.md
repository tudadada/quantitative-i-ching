# Sàng lọc ứng dụng Kinh Dịch Định Lượng

Project G v1.0 ngày 09/12/2026. Pha độc lập theo giới hạn 0621 đã duyệt. Chưa tìm thấy PROJECT_BRIEF.md hoặc WORK_LOG.md trong thư mục Kinh Dich Dinh Luong. Phạm vi gồm nghiên cứu công nghệ máy tính và thần kinh tính toán, sau đó làm một nguyên mẫu độc lập. Mã và dữ liệu hiện có giữ nguyên.

| Bài toán | Dữ liệu và đối chứng | Vì sao phù hợp | Điểm cần vượt qua |
|---|---|---|---|
| Cảnh báo độ trễ dịch vụ | DeathStarBench để tạo tải có kiểm soát. AIOpsArena có chỉ số phút và mốc gây lỗi. Đối chứng gồm ngưỡng độ trễ, logistic, cây tăng cường và Markov với tiên nghiệm đều. | Có thời điểm vi phạm rõ. Có thể dùng các tín hiệu tải, CPU, hàng đợi, bộ nhớ, dịch vụ phụ thuộc và yêu cầu thử lại. Có thể đo số phút báo trước. | Cần xác nhận nguồn có chỉ số p95 phù hợp và đủ lần suy giảm độc lập trước khi dùng làm dữ liệu kiểm tra. Lỗi đột ngột có thể thiếu tín hiệu báo trước. |
| Dự báo đổi giai đoạn ngủ | Sleep-EDF Expanded có 197 bản ghi và nhãn giai đoạn. Đối chứng gồm duy trì giai đoạn, đặc trưng phổ EEG và mô hình chuyển trạng thái. | EEG có chuỗi trạng thái theo thời gian và có nhãn tham chiếu. Có thể thử dự báo epoch tiếp theo. | Phải chia theo người, chỉ dùng tín hiệu có sẵn tại thời điểm dự báo. Mô hình Markov có ràng buộc chuyển giai đoạn đã có tiền lệ. |
| Phát hiện suy giảm mô hình giao diện não–máy tính | BCI Competition IV 2a có hai phiên mỗi người. Đối chứng gồm điểm tin cậy bộ phân loại và phép đo độ trôi đặc trưng. | Có thể kiểm tra ảnh hưởng của thay đổi tín hiệu giữa các phiên. | Nhãn chính là loại vận động tưởng tượng. Mốc suy giảm phải định nghĩa gián tiếp bằng lỗi theo cửa sổ. Ít phiên độc lập để kiểm tra báo sớm. |

Chọn cảnh báo độ trễ vì sự kiện đích dễ đo, có thể thử cả suy giảm từ từ lẫn lỗi đột ngột, và có đối chứng trực tiếp để tách tác dụng của tiên nghiệm một hào. Google SRE đã chuẩn hóa nhóm tín hiệu giám sát dịch vụ. Seer đã dự báo vi phạm chất lượng dịch vụ bằng dữ liệu truy vết và học sâu. Phạm vi đề xuất của nguyên mẫu là một đặc trưng rủi ro chuyển trạng thái 64 quẻ với phép đối chứng thay đúng tiên nghiệm. Chưa xác lập tính mới trên toàn bộ tài liệu khoa học.

## Tài liệu tham khảo

- Google SRE, giám sát dịch vụ và nhóm tín hiệu chính. [Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/)
- Nghiên cứu Seer về dự báo vi phạm chất lượng dịch vụ. [Leveraging Deep Learning to Improve the Performance Predictability of Cloud Microservices](https://arxiv.org/abs/1905.00968)
- Bộ ứng dụng kiểm chuẩn vi dịch vụ. [DeathStarBench](https://github.com/delimitrou/DeathStarBench)
- Dữ liệu theo phút và mốc sự cố gây chủ động. [AIOpsArena](https://github.com/AIOpsArena/dataset/blob/main/README.md)
- Bản ghi giấc ngủ và nhãn giai đoạn. [Sleep-EDF Expanded](https://physionet.org/content/sleep-edfx/1.0.0/)
- Tiền lệ về Markov ràng buộc trong phân giai đoạn ngủ. [Transition-constrained hidden Markov model](https://link.springer.com/article/10.1186/1475-925X-11-52)
- Dữ liệu vận động tưởng tượng qua EEG. [BCI Competition IV, tập 2a](https://www.bbci.de/competition/iv/desc_2a.pdf)
