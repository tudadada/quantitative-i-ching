# Tiền đăng ký V6 — Hai phép tính Kinh Dịch mới: "Biến từ dưới lên" và "Quẻ biến thực nghiệm"

**Viết ngày 2026-11-27, TRƯỚC khi tính bất kỳ kết quả nào của V6.** File này được lưu sang máy của người dùng trước khi chạy `run_v6.py`. Không được sửa sau khi chạy. Mọi phân tích ngoài danh sách dưới đây đều ghi là *khám phá*.

## 1. Câu hỏi
Thêm phép tính Kinh Dịch có cấu trúc vào bộ đặc trưng tốt nhất **không có Kinh Dịch** (L12 = đường trung bình động + sigmoid một chiều, tương đương C3/Lean12 của V3) thì dự báo suy thoái Mỹ trong 12 tháng tới có tốt hơn **ngoài mẫu** hay không?

## 2. Sáu hào (giữ nguyên V5, không chỉnh)
Thứ tự hào 1 → 6, đã cố định từ `Fuzzy_IChing_V5_Recession_EWS/PREREGISTRATION.md`: đường cong (min 18 tháng), thắt chặt Fed 12 tháng, CPI YoY, tín dụng BAA Δ6, Sahm, sản xuất công nghiệp YoY. Ngưỡng, thang và độ dốc giữ nguyên theo `v5/hexagram.py`.

Thứ tự này đi từ biến **báo trước sớm** (hào dưới) đến biến **xảy ra đồng thời** (hào trên), đúng tinh thần Kinh Dịch: biến đổi bắt đầu từ hào dưới.

Mọi đặc trưng trễ 1 tháng (độ trễ công bố).

## 3. Mốc so sánh L12 (không Kinh Dịch)
- x̃ = EMA(α = 0.3) của mỗi biến hào.
- μᵢ = sigmoid bất đối xứng của V5 áp lên x̃ᵢ (6 cột).
- vᵢ = (x̃ᵢ(t) − x̃ᵢ(t−1)) / scale_highᵢ (6 cột).
- Tổng 12 cột.

## 4. Mô-đun I1 — "Biến từ dưới lên" (3 cột, tính từ μ của L12)
- `C_bot` = (1/6) Σ_{k=1..6} Π_{i≤k} μᵢ — mức "nguy hiểm liền mạch từ hào 1 lên".
- `dC_bot6` = C_bot(t) − C_bot(t−6) — tốc độ mặt trận nguy hiểm leo lên.
- `D_dis` = (1/5) Σ_{k=2..6} μₖ Π_{i<k}(1 − μᵢ) — mức "hào trên động khi các hào dưới còn yên" (lộn xộn, nghi báo nhầm).

## 5. Mô-đun I2 — "Quẻ biến thực nghiệm" (2 cột, không dùng nhãn)
- Quẻ tháng t: bitᵢ = 1{μᵢ > 0.5}, số quẻ = Σ bitᵢ·2^(i−1).
- Ma trận chuyển quẻ ước lượng **nhân quả**: chỉ dùng các lần chuyển quan sát được tới tháng t.
  - P(a→b) = (N(a→b) + α·prior(a→b)) / (N(a) + α), với α = 6.
  - Tiên nghiệm "hào biến một bậc": ở yên 0.70; sang quẻ khác đúng 1 hào 0.05 mỗi hào; khác ≥ 2 hào là 0.
- `hit12` = xác suất chạm vùng nguy hiểm D = {quẻ có ≥ 3 hào dương} trong ≤ 12 bước, xuất phát từ quẻ hiện tại (= 1 nếu đang ở D).
- `en6` = kỳ vọng số hào dương sau 6 bước.

## 6. Mô hình và giao thức
- **Mô hình** (logistic, chuẩn hóa, class_weight = balanced, C = 1, như V5):
  - L12;
  - L12 + I1;
  - L12 + I2;
  - L12 + I1 + I2.
  - Đường cong lợi suất đơn (B1) chỉ để tham chiếu.
- **P-chính: Mỹ dài hạn.**
  - Đường cong = GS10 − TB3MS để có dữ liệu từ 1950s; các biến khác như V5.
  - Dự báo thời gian thực giả lập từ **1972-01 đến hết dữ liệu**: chỉ dùng nhãn với s ≤ t − 24, huấn luyện lại mỗi 12 tháng.
  - Gồm 7 cuộc suy thoái: 1973, 1980, 1981, 1990, 2001, 2008, 2020.
- **P-phụ 1:** bỏ từng cuộc suy thoái (LORO) trên cùng dữ liệu dài hạn.
- **P-phụ 2:** dữ liệu V5 gốc (đường cong T10Y2Y), thời gian thực từ 1990-01.

## 7. Tiêu chí ĐẠT (cho từng mô-đun M ∈ {I1, I2})
1. **P-chính:**
   - ΔAUC(L12+M − L12) > 0, với p một phía (block bootstrap ghép cặp, khối 24 tháng, 2000 lần) qua hiệu chỉnh Holm cho 2 mô-đun (mức α tổng 0.05);
   - **và** ΔBrier ≤ 0.
2. **P-phụ 1 và P-phụ 2:** ΔAUC > 0 (cùng dấu) ở cả hai.

M ĐẠT khi thỏa cả 1 và 2. Nếu M ĐẠT, kết luận: "phép tính Kinh Dịch M mang thông tin dự báo mà bộ lọc + sigmoid không có". Nếu KHÔNG ĐẠT, ghi nhận trung thực; không chỉnh tham số rồi chạy lại dưới cùng tên.

## 8. Kiểm tra cơ chế (mô tả, không tính ĐẠT)
Với mỗi cuộc suy thoái, ghi thứ tự tháng đầu tiên mỗi hào chuyển dương trong 24 tháng trước đỉnh, để xem biến đổi có thật sự "đi từ dưới lên" không.

## 9. Không làm trong V6
- Bộ OECD (CA/GB/DE): không có biến thất nghiệp và sản xuất, nên không dựng được đủ 6 hào cùng nghĩa.
- Luân chuyển tài sản và bài ít mẫu: để vòng sau, nếu có mô-đun ĐẠT.
