# Nguyên mẫu cảnh báo sớm độ trễ dịch vụ

Mục tiêu là dự báo mốc xác nhận vi phạm trong 10 phút tới, khi p95 hiện còn dưới 250 ms. Mốc xác nhận là phút thứ ba liên tiếp có p95 từ 250 ms. Đây là định nghĩa vận hành của mô phỏng.

## Cơ chế

Sáu hào biểu diễn sáu số đo vượt hoặc dưới ngưỡng học từ tập huấn luyện. 64 trạng thái có thể chuyển theo ma trận Markov. Tiên nghiệm dành trọng số 0,70 để giữ nguyên và 0,05 cho mỗi trạng thái khác đúng một hào. Số đếm quan sát vẫn cho phép chuyển nhiều hào. Từ ma trận, tính điểm tích lũy khả năng gặp trạng thái có độ trễ vượt ngưỡng trong 10 bước. Đây là đặc trưng đầu vào. Nhãn huấn luyện của bộ phân loại là vi phạm kéo dài đủ ba phút. Mô hình đối chứng phân đều 0,30 cho 63 ô ngoài đường chéo và giữ nguyên các thành phần khác.

## Kết quả mô phỏng

72 đợt chạy mô phỏng với ba kịch bản, chia 40 đợt huấn luyện, 16 đợt chọn ngưỡng và 16 đợt kiểm tra độc lập. Tập kiểm tra có 4.573 phút đủ điều kiện, 385 phút dương và 53 sự kiện có cửa sổ cảnh báo.

| Mô hình | Average Precision | Báo sai ở phút âm | Sự kiện báo trước | Báo trước trung vị khi phát hiện |
|---|---:|---:|---:|---:|
| Ngưỡng độ trễ hiện tại | 0,31182 | 5,90% | 45/53 | 6 phút |
| Logistic trên tín hiệu gốc | 0,65322 | 5,83% | 47/53 | 10 phút |
| Cây tăng cường trên tín hiệu gốc | 0,69938 | 5,28% | 49/53 | 10 phút |
| Cây + đặc trưng trạng thái | 0,70180 | 5,71% | 49/53 | 10 phút |
| Cây + Markov tiên nghiệm đều | 0,70366 | 5,64% | 49/53 | 10 phút |
| Cây + Markov ưu tiên một hào | 0,70359 | 5,44% | 49/53 | 10 phút |

Chênh AP với cây dùng tín hiệu gốc là +0,00420 (khoảng bootstrap 95% [−0,00183; +0,01256]). Chênh với Markov tiên nghiệm đều là −0,00007 (khoảng [−0,00715; +0,00788]). Tiêu chí chốt trước không đạt. Kịch bản xuống cấp dần cho AP 0,83800 với một hào so với 0,83147 với tiên nghiệm đều. Kết quả theo kịch bản chỉ mô tả, chưa có kiểm định riêng.

Các ngưỡng nhắm mức báo sai 5% trên tập chọn ngưỡng, nên tỷ lệ báo sai thực tế ở bảng không bằng nhau. Cực đại của thời gian báo trước là 10 phút theo thiết kế. Tất cả số liệu đến từ mô phỏng, chưa xác thực trên hệ thống vận hành hoặc dữ liệu thần kinh.

## Tái lập

Cần Python 3.10+, NumPy, pandas và scikit-learn. Chạy từ thư mục giải nén.

    python pilot.py --output results

PROTOCOL.md ghi thiết kế chốt trước. RESEARCH.md ghi quyết định khoanh vùng và nguồn. results/summary.json chứa kết quả và khoảng bootstrap. results/predictions.csv chứa điểm theo phút.

Quyết định bàn giao: giữ cả hai tiên nghiệm làm đối chứng khi kiểm tra trên hệ thống vi dịch vụ. Khi chọn dữ liệu thật, xác nhận p95 theo phút và mốc vi phạm trước, rồi chia theo đợt tải hoặc sự cố độc lập. Chỉ cân nhắc triển khai cảnh báo khi thấy lợi ích ngoài mẫu ở cùng mức báo sai.
