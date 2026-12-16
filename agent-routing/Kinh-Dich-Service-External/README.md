# Kiểm định ngoài mô phỏng

Tiếp nối nguyên mẫu cảnh báo độ trễ, theo Project G v1.0 và phạm vi 0621 đã duyệt. Không sửa mô hình gốc. Bản này cho phép chạy cùng phép so sánh trên một CSV telemetry đã chuẩn hóa.

## Tình trạng dữ liệu

[AIOpsArena](https://github.com/AIOpsArena/dataset) mô tả ba ngày telemetry thử nghiệm, số đo theo phút, bản ghi yêu cầu và mốc gây lỗi. Tài liệu xác nhận cấu trúc, còn tệp số liệu chưa tải được trong môi trường chạy. Chưa xác minh độ phủ p95, đơn vị thời lượng, sáu tín hiệu hoặc mức độc lập giữa các sự cố. [RCAEval](https://github.com/phamquiluan/RCAEval) là nguồn đối chiếu thứ hai, có nhiều đợt sự cố. Nhãn gây lỗi không được dùng thay nhãn vi phạm độ trễ.

## Hợp đồng dữ liệu

CSV có một hàng cho mỗi phút của một đợt chạy, với các cột sau.

- run: mã đợt đo độc lập. Các dịch vụ cùng chịu một sự cố chung không được chia sang các tập khác nhau.
- minute: số phút nguyên, liên tục, bắt đầu bằng 0 trong mỗi đợt.
- scenario: tên nhóm kịch bản.
- split: train, validation hoặc test. Gán theo đợt độc lập trước khi xem điểm kiểm tra. Mỗi đợt chỉ thuộc một tập.
- latency: độ trễ p95 của yêu cầu đầu vào, đơn vị ms. Khi tính từ truy vết, kiểm tra đơn vị và chỉ chọn một điểm đo nhất quán cho mỗi yêu cầu. Không dùng p95 của từng dịch vụ con thay cho p95 đầu cuối.
- traffic, cpu, queue, memory, dependency, retries: sáu số đo cùng khung phút. Duy trì cùng ý nghĩa và đơn vị trong mọi đợt. Nếu nguồn thiếu một tín hiệu, ghi rõ phép thay thế và chốt thiết kế mới trước khi kiểm tra.

Bộ nạp từ chối dữ liệu thiếu, giá trị không hữu hạn, phút trùng hoặc bị gián đoạn, đợt chạy thuộc nhiều tập và tập không có cả hai lớp nhãn. Chọn các đoạn liên tục theo thời gian thực. Không nối qua khoảng trống, và không điền telemetry thiếu bằng số 0. Hai đợt mỗi tập chỉ là mức tối thiểu để chương trình chạy. Kết luận thực nghiệm cần đủ sự cố độc lập và công bố độ bất định.

## Chạy

Cần Python 3.10+, NumPy, pandas và scikit-learn.

    python pilot.py --telemetry telemetry.csv --output results-external

Chương trình tự tạo nhãn từ mốc 250 ms trong ba phút liên tiếp và dự báo trước tối đa 10 phút. Dùng mốc 250 ms nếu phù hợp với nguồn. Khi nguồn có SLO khác, chốt ngưỡng theo tài liệu hoặc tập huấn luyện trước khi xem kết quả kiểm định. Tiên nghiệm một hào, tiên nghiệm đều, mô hình cây dùng tín hiệu gốc và cách đo giữ theo nguyên mẫu.

CSV đối chứng đi kèm được tạo từ mô phỏng đã dùng ở vòng trước. results-fixture xác nhận đường chạy CSV. Chưa có kết quả dữ liệu AIOpsArena hoặc RCAEval.

    python pilot.py --telemetry telemetry-fixture.csv --output results-fixture
