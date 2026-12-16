# Kết quả H4 — ICSP làm ngôn ngữ chuyển giao AI→AI (người đọc: 6 phiên agent-X độc lập)

Chạy: `python icsp/h4/h4_score.py --set agent-X`. 40 tình huống (dùng lại của H3), 2 người đọc mỗi điều kiện.

| | J: JSON thường | F: ICSP đủ lớp | H: ICSP chỉ tiêu đề |
|---|---|---|---|
| Nhóm A đúng | 99.6% | 99.6% | 77.5% |
| Nhóm B đúng (thông tin) | 100% | **100%** | 0% |
| Brier C1 (thấp = tốt) | **0.171** | 0.212 | 0.186 |
| AUC C1 | **0.85** | 0.75 | 0.80 |
| Lệch C1 giữa 2 người đọc | **2.4** điểm % | 4.2 | 5.1 |
| Trùng hành động D1 | 85% | **95%** | 92.5% |
| Độ dài thông điệp | 1355 ký tự | 1367 | **285** |

| Tiêu chí tiền đăng ký (F so với J) | Kết quả |
|---|---|
| 1. Nhất quán (lệch C1 nhỏ hơn ≥ 2 điểm % VÀ trùng D1 không kém) | **Không đạt**: D1 trùng nhiều hơn (95% so với 85%) nhưng lệch C1 lớn hơn |
| 2. Nhóm A không kém | Đạt |
| 3. Nhóm B ≥ 95% | **Đạt**: lớp `levels` đã sửa được lỗi mất thông tin của H3 |
| 4. Brier không tệ hơn quá 0.01 | **Không đạt** (+0.04) |
| 5. Gọn hơn | **Không đạt** (dài như nhau) |

**KẾT LUẬN H4: KHÔNG ĐẠT.**

## Điều học được
1. **Thiết kế chia lớp có tác dụng đúng chỗ:** mức gốc (`levels`) giữ được toàn bộ thông tin (nhóm B 100%, H3 chỉ có 0%).
2. **Hành động nhất quán hơn:** hai Agent B đọc ICSP chọn cùng hành động ở 95% tình huống, so với 85% khi đọc JSON thường. Đây là tín hiệu tích cực duy nhất cho ý tưởng "ngôn ngữ chung", nhưng mẫu nhỏ (40 tình huống).
3. **Phán đoán rủi ro lại kém đi, lặp lại H3:** người đọc ICSP cho tháng bình thường rủi ro cao hơn (29% so với 24%), nên khả năng phân biệt giảm (AUC 0.75 so với 0.85). Nhãn "nguy hiểm / hào động" có vẻ kéo phán đoán về phía lo ngại.
4. **Lỗi đặc tả v0.1 do người đọc phát hiện:**
   - Bản chỉ tiêu đề **không mang định nghĩa hào**. Người đọc phải đoán hào nào là biến nào và đoán sai (nhóm A chỉ còn 77.5%). → v0.2: tiêu đề phải kèm danh sách `id` của 6 hào, hoặc nhúng registry.
   - **Làm tròn gây mâu thuẫn:** giá trị 0.4999 hiển thị "0.50" nhưng `state = 0`. → v0.2: quy định `state` là căn cứ chính thức, và hiển thị giá trị với đủ chữ số để không trái với `state`.
   - Nhãn dài dòng làm thông điệp đầy đủ không gọn hơn JSON. → v0.2: tách nhãn sang registry, thông điệp chỉ mang `id`.

## Giới hạn
Người đọc đều là agent-X. Cần kiểm lại với LLM khác và với v0.2 trước khi kết luận về ý tưởng ngôn ngữ chung.
