# Kết quả H4 với ICSP v0.4: thêm hướng Tứ Tượng (2026-11-29)

| Nhóm | Brier | AUC của C1 | \|ΔC1\| giữa 2 người | D1 trùng | Tương quan C1 với p | \|C1 − p\| | Độ dài |
|---|---|---|---|---|---|---|---|
| J (JSON) | **0.166** | **0.881** | 3.9 điểm % | **0.925** | 0.83 | 0.137 | 1355 |
| F (v0.4, có hướng) | 0.201 | 0.774 | **1.2** | 0.90 | 0.90 | 0.054 | 854 |
| P (v0.3, chạy lại) | 0.204 | 0.777 | 1.7 | 0.90 | 0.88 | 0.052 | 769 |

## Tiêu chí chính (F so với J): 3/5, KHÔNG ĐẠT
| Tiêu chí | Kết quả | Chi tiết |
|---|---|---|
| 1. Nhất quán | không đạt | \|ΔC1\| tốt hơn rõ (1.2 so với 3.9 điểm %), nhưng D1 trùng 0.90 < 0.925 |
| 2. Đúng nhóm A | đạt | |
| 3. Thông tin nhóm B | đạt | |
| 4. Brier | không đạt | 0.201 so với 0.166 |
| 5. Gọn | đạt | |

## Tiêu chí phụ: hướng có giúp không?
**Không.**
- Brier(F) − Brier(P) = −0.003, CI95 [−0.014; +0.005].
- Mức cải thiện nhỏ hơn ngưỡng 0.01 đặt trước.

## Diễn giải
- Người đọc ICSP làm đúng như đặc tả yêu cầu: **lấy xác suất của mô hình làm căn cứ** (\|C1 − p\| ≈ 0.05). Vì vậy độ chính xác của họ bị giới hạn ở mức của chính mô hình (Brier 0.186 trên 40 tình huống).
- Người đọc JSON tự lệch khỏi mô hình (\|C1 − p\| ≈ 0.14) và đoán tốt hơn mô hình.
- Thêm thông tin xu hướng vào ICSP không thay đổi được điều này, vì người đọc không dùng nó để tự hiệu chỉnh.
- **Tiêu chí 4 thực chất đang đo chất lượng mô hình của bên gửi**, không phải chất lượng của ngôn ngữ.
- Tiêu chí D1 dao động giữa các đợt chạy: v0.3 đạt 0.93, P (chính v0.3) ở đợt này chỉ 0.90. Với 40 tình huống, 1 tình huống chênh tương ứng 2.5 điểm %.
