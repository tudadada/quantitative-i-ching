# Tiền đăng ký V8 — Khối 3×3×3, giá trị −1/0/+1, trục do dữ liệu tự gom

**Viết ngày 2026-11-27, TRƯỚC khi tính bất kỳ kết quả nào của V8.** File này được lưu sang máy người dùng trước khi chạy. Không sửa sau khi chạy.

## 1. Bối cảnh
- V7 cho thấy cách gom trục do người đặt (Thiên/Địa/Nhân theo ý nghĩa) xếp hạng 11/15 (khám phá), tức là có thiên kiến.
- Người dùng chọn: quy mỗi trục về {−1, 0, +1}, tạo khối 27 ô với tâm (0,0,0) là trạng thái cân bằng.

## 2. Mã hóa
- 6 biến V5, hàm thuộc μ của V5, số liệu trễ 1 tháng.
- **Gom 3 cặp (không dùng nhãn, chỉ dữ liệu quá khứ):** ở mỗi lần huấn luyện lại, chọn trong 15 cách ghép cách có tổng |tương quan Pearson| trong cặp **nhỏ nhất**. Tương quan tính trên các đặc trưng của tập huấn luyện. Ý tưởng: ghép biến bổ sung cho nhau, không ghép biến trùng thông tin.
- **Điểm trục:** s = max(μ hai biến trong cặp).
- **Tọa độ trục:** −1 nếu s < 0.3; 0 nếu 0.3 ≤ s ≤ 0.7; +1 nếu s > 0.7.
- **Ô:** (x, y, z) ∈ {−1, 0, 1}³, tổng cộng 27 ô. Thứ tự 3 trục không ảnh hưởng (khoảng cách đối xứng).
- **Khoảng cách:** tổng |chênh lệch tọa độ| (0 đến 6).

## 3. Phép tính trên khối
- `c27_risk` = r̂(ô hiện tại), cùng công thức làm mượt như V7: K = exp(−khoảng cách), a = 5. Chỉ dùng nhãn của tập huấn luyện.
- `c27_speed6` = tổng |Δ tọa độ| trong 6 tháng gần nhất.

## 4. Mô hình (logistic như V5–V7)
- B1 (đường cong);
- L12;
- Cube64_V7 (bản tiền đăng ký V7, gom cố định);
- **Cube27** = [c27_risk, c27_speed6];
- **L12+Cube27**;
- **B1+Cube27**.

## 5. Giao thức (giống V6, V7)
- **Chính:** dữ liệu dài hạn, thời gian thực từ 1972-01, nhãn s ≤ t − 24, huấn luyện lại 12 tháng một lần. Cách gom và r̂ được tính lại mỗi lần huấn luyện.
- **Phụ 1:** LORO.
- **Phụ 2:** dữ liệu V5, thời gian thực từ 1990-01.

## 6. Tiêu chí ĐẠT (Holm cho 3 giả thuyết, α tổng 0.05)
- **H8a:** Cube27 > Cube64_V7. Kiểm xem việc bỏ gom theo tên và dùng −1/0/+1 có tốt hơn không.
- **H8b:** L12+Cube27 > L12.
- **H8c:** B1+Cube27 > B1. Kiểm xem khối có thêm thông tin trên nền đường cong lợi suất không; đây là câu hỏi thực tế nhất.

Mỗi giả thuyết ĐẠT khi:
1. Ở giao thức chính: ΔAUC > 0 với p một phía (block bootstrap 24 tháng, 2000 lần) dưới ngưỡng Holm, **và** ΔBrier ≤ 0;
2. **và** ΔAUC > 0 ở cả hai giao thức phụ.

## 7. Mô tả
- Cách gom được chọn qua thời gian.
- Tỷ lệ suy thoái theo 27 ô (trên toàn mẫu, chỉ để nhìn).
