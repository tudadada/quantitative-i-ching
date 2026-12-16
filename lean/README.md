# Thử nghiệm Lean 4 cho Kinh Dịch Định Lượng

Ngày 12/12/2026. Căn cứ Project G v1.0 và phạm vi 0621 đã duyệt. Thử nghiệm độc lập trên phép biến một hào, giữ nguyên mã và dữ liệu nghiên cứu. Chưa tìm thấy PROJECT_BRIEF.md hay WORK_LOG.md của Kinh Dịch Định Lượng.

## Quy ước

Mô hình đặc tả sáu hào bằng sáu giá trị Boolean. Theo V6, hào 1 là bit thấp nhất của mã 0–63. Đối chiếu trực tiếp với ma trận _prior() trong Fuzzy_IChing_V6_HaoDong_QueBien/v6_features.py. Ma trận prior gán 0,05 cho từng quẻ lân cận một hào và 0,70 cho trạng thái giữ nguyên. Chuyển tiếp học từ dữ liệu trong add_i2 có thể thay đổi nhiều hào.

## Kết quả và phạm vi

- Python tham chiếu dùng cách tách chữ số nhị phân và đổi giá trị đúng một vị trí. Đã khớp 384/384 đầu vào với _prior(). Đã kiểm tra tập quẻ lân cận, trọng số giữ nguyên và tổng xác suất của đủ 64 hàng.
- Lean 4.19.0 trên Windows x64 đã chấp nhận flip_twice và flip_commutes. Bảng comparison-lean.csv do Lean xuất khớp 384/384 trường hợp với V6, đồng thời kiểm tra đủ 64 hàng của ma trận prior.
- comparison.csv là bảng tham chiếu Python. Kết luận giới hạn ở ma trận prior, quy ước mã hóa và phép biến một hào. Kết quả dự báo không thuộc phạm vi thử nghiệm.

## Tái lập

Cần Lean 4 trên PATH, cùng Python có NumPy và pandas. Từ thư mục giải nén, chạy trong PowerShell.

    python compare_v6.py "E:\Project G\3. Kinh_Dich_Dinh_Luong" --csv comparison-lean.csv

Lệnh kiểm tra hai chứng minh bằng Lean, sau đó chạy mô hình để lấy 384 dòng và đối chiếu trực tiếp với V6. Nếu chỉ cần tái lập bản đối chiếu tham chiếu hiện tại, thêm --python-only. Có thể chỉ định đường dẫn tới lean.exe bằng --lean.

Đã đạt tiêu chí đóng thử nghiệm. Trên máy này, có thể thêm --lean "E:\Project G\1. Duythuc\lean-toolchain\lean-4.19.0-windows\bin\lean.exe" để dùng trực tiếp bản trên ổ E. Tên cột line_1_to_6 trong CSV dùng thứ tự hào 1–6 cho người đọc, còn Lean dùng chỉ số 0–5.

## Kiểm chứng ma trận chuyển quẻ V6

Lean 4.19.0 chấp nhận các chứng minh. Đối chiếu đạt 110.592/110.592 ô, sai số tuyệt đối lớn nhất 1,11 × 10^-16.

Phase 2 theo 0621 đã duyệt. Giới hạn ở ma trận tiên nghiệm và công thức cập nhật, giữ nguyên mã và dữ liệu V6.

- Transition.lean dùng đường chéo 14/20, quẻ lân cận một hào 1/20 và các ô khác 0/20. Lean kiểm tra tổng tử số bằng 20 cho đủ 64 hàng.
- Với alpha = A/B dương, mỗi hàng cập nhật có tử số 20*B*n + A*w và mẫu số chung 20*(B*tổng số đếm + A). Chứng minh tổng các tử số bằng mẫu số, mẫu số dương, và tử số không âm nhờ kiểu Nat. Hàng chưa quan sát rút gọn về phân bố tiên nghiệm.
- compare_transition.py gọi hàm add_i2 hiện có và thu ma trận tại đầu vào của hit_prob. Chương trình đối chiếu cả 64×64 ô ở 9 thời điểm với alpha 6, 1/2 và 7/3. Dãy mẫu có hàng chưa từng quan sát, chuyển tiếp lặp và chuyển tiếp đổi nhiều hào. Sai số tuyệt đối cho phép là 1e-12.
- Việc đối chiếu tập trung vào ma trận. Trong phép thử, hit_prob được thay bằng hàm thu ma trận. Kết quả này không đánh giá hit_prob, mức hiệu chuẩn hay độ chính xác dự báo.

    python compare_transition.py "E:\Project G\3. Kinh_Dich_Dinh_Luong" --lean "E:\Project G\1. Duythuc\lean-toolchain\lean-4.19.0-windows\bin\lean.exe"

V6 có mục tiêu cảnh báo suy thoái trong 12 tháng tới. Báo cáo RESULTS_V6.md ghi I2 nâng AUC từ 0,708 lên 0,729 ở giao thức chính (p = 0,13), giảm ở giao thức bỏ từng cuộc suy thoái và không đạt tiêu chí tiền đăng ký.
