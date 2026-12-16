# Tiền đăng ký — H9: Kiểm chứng ICSP v0.6 Tầng 2 (đa mô hình, bảng hành động và kết hợp Router Tầng 1)

**Khóa cố định trước khi sinh bất kỳ câu trả lời LLM nào cho H9.**

## 1. Lý do mở H9 (từ kiểm toán H6–H8 và hoàn thiện Tầng 1)
1. **Sửa lỗi bộ chấm `C1 = 1%`:** `h6_score.py` và `h78_score.py` từng dùng `x / 100 if x > 1 else x`, làm `C1 = 1` (1%) biến thành `100%`. Từ H9 trở đi, `C1` trên thang `0–100` bắt buộc quy đổi bằng `clip(x / 100.0, 0, 1)`.
2. **Tách nhiễu hiệu chỉnh ở bài nhiều biến thưa (`PhysioNet 2019`):** ở H9b, mô hình bên gửi vẫn học thuần trên 1.000 bệnh nhân đầu nhưng dùng `class_weight="balanced"` (và gắn `p_calibrated = true`, `base_rate_train = 0.0223`) để xác suất đầu ra khớp mặt bằng mẫu đánh giá cân bằng `50/50` mà không đụng tới tập kiểm tra.
3. **Đánh giá cả hai chế độ Tầng 2:** (i) chuẩn `F vs J` trên toàn bộ 40 ca như H6–H8, và (ii) **Pipeline 2 tầng (`T1 + T2`)** trong đó Router Tầng 1 xử lý tất định các ca rõ ràng (`PASS` / `AUTO_ACTION` / `ESCALATE_MISSING`) và chỉ đẩy các ca `LLM_DEEP_INSPECT` (với gói `T2_a`/`T2_b`) sang LLM.

## 2. Hai nhánh thí nghiệm (dùng seed mới để tránh lặp mẫu H7/H8)
- **H9a — Nước cửa sông (`usgs_estuary@2`, seed `907`):** 40 ca (20 dương / 20 âm từ `2025-01` trở đi), giữ nguyên mô hình `logreg_hypoxia12h`, bổ sung bảng `actions` trong `registry_card`.
- **H9b — Hồi sức tích cực (`icu_sepsis@2`, seed `909`):** 40 ca (20 dương / 20 âm từ các bệnh nhân `> 1000`, `t >= 6`), dùng `logreg_sepsis_bal` (`class_weight="balanced"`), `p_calibrated = true`, mã hóa ICSP v0.6 (`with_label=False` mặc định cho giao tiếp AI→AI, giữ `axes` trong từng mạng).

## 3. Điều kiện so sánh (hỗ trợ đa họ LLM qua `--set <model_family>`)
Mỗi nhánh và mỗi họ LLM (ví dụ `agent-X`, `gemini`, `gpt`, `local`) chạy 2 phiên độc lập/điều kiện, đáp án giấu:
- **J:** JSON chuỗi thời gian gốc kèm `model_prob`.
- **F:** ICSP v0.6 đủ lớp (`with_label=False`, giữ `axes`, kèm `registry_card` có bảng `actions`).
- **H:** ICSP v0.6 lược bỏ `body` (`strip_body`).
- **T2:** Chỉ gồm các ca được Router Tầng 1 gắn tuyến `LLM_DEEP_INSPECT` (kèm `handoff.reasons` để LLM Tầng 2 biết lý do được gọi).

## 4. Quy tắc quyết định ĐẠT (`F` so với `J`)
`F` **ĐẠT** khi đồng thời thỏa 5 tiêu chí:
1. `|ΔC1|` trung bình của `F` nhỏ hơn `J` ít nhất `2.0` điểm % (sau làm tròn 6 chữ số), **và** tỉ lệ trùng `D1` của `F ≥ J`.
2. Độ chính xác `A1–A4` của `F ≥ J − 0.01`.
3. Độ chính xác cấu trúc `A5` của `F ≥ 0.95`.
4. `Brier(F) ≤ Brier(J) + 0.01`.
5. Độ dài trung bình (ký tự) thông điệp `F < J` (với `H9b`, báo cáo riêng cả khi dùng toàn bộ `F` lẫn khi kết hợp 2 tầng `T1 + T2`).

**Tiêu chí phụ cho Pipeline 2 tầng (`T1 + T2` so với `J`):**
- Tỉ lệ ca giảm tải khỏi LLM (`1 − |T2|/40`) ≥ `25%`, trong khi độ chính xác `A1–A5`, `Brier` và `|ΔC1|` trên tập gộp 40 ca không tệ hơn `J` quá ngưỡng ở trên.

## 5. Cam kết trung thực
- Mọi kết quả âm ở từng nhánh, từng họ LLM, hoặc từng tiêu chí đều được báo cáo đầy đủ.
- Không chỉnh sửa tham số `RouterConfig` hoặc bảng `actions` sau khi đã xem câu trả lời của LLM.
