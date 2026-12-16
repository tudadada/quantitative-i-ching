# Kết quả H4 lặp lại với ICSP v0.2 (2026-11-27)

Tiền đăng ký: `PREREGISTRATION_H4_v0.2.md` (giữ nguyên 5 tiêu chí). 6 người đọc agent-X độc lập, đáp án giấu trong lúc làm bài.

| Điều kiện | Đúng nhóm A | Thông tin nhóm B | Brier | AUC của C1 | \|ΔC1\| giữa 2 người (điểm %) | D1 trùng nhau | Độ dài (ký tự) |
|---|---|---|---|---|---|---|---|
| J (JSON thường) | 0.998 | 1.000 | **0.151** | **0.927** | 4.1 | 0.875 | 1355 |
| F (ICSP v0.2 đủ lớp) | 1.000 | 1.000 | 0.224 | 0.743 | **3.5** | **0.925** | **693** |
| H (chỉ tiêu đề v0.2) | 0.996 | 0.000 | 0.212 | 0.748 | 2.85 | 0.975 | 332 |

- Tiêu chí 1 (nhất quán): KHÔNG ĐẠT, dù F nhất quán hơn J ở cả hai chỉ số (chưa đủ mức yêu cầu).
- Tiêu chí 2 (đúng nhóm A): ĐẠT.
- Tiêu chí 3 (thông tin nhóm B): ĐẠT.
- Tiêu chí 4 (Brier): KHÔNG ĐẠT — xấu hơn J rõ (0.224 so với 0.151), giống v0.1.
- Tiêu chí 5 (gọn): ĐẠT (từ KHÔNG ĐẠT ở v0.1).

**Kết luận:** KHÔNG ĐẠT (3/5, tăng từ 2/5 ở v0.1). Bản sửa giải quyết được lỗi gọn và lỗi mâu thuẫn hiển thị; điểm yếu còn lại là người đọc ICSP ước lượng xác suất kém hơn (AUC 0.74 so với 0.93) — dù cùng có xác suất của mô hình trong thông điệp, nhãn quẻ dường như kéo phán đoán của người đọc lệch khỏi con số đó.
