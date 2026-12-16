# Kết quả H4 với ICSP v0.3 (2026-11-29)

Tiền đăng ký: `PREREGISTRATION_H4_v0.3.md`. 6 người đọc agent-X độc lập, đáp án giấu trong lúc làm bài.

| Nhóm | Đúng nhóm A | Thông tin nhóm B | Brier | AUC của C1 | \|ΔC1\| giữa 2 người | D1 trùng | Độ dài |
|---|---|---|---|---|---|---|---|
| J (JSON thường) | 1.000 | 1.000 | **0.165** | **0.896** | 4.2 điểm % | 0.90 | 1355 |
| F (v0.3, có tên quẻ) | 1.000 | 1.000 | 0.200 | 0.793 | **1.4** | 0.93 | **769** |
| N (v0.3, không tên quẻ) | 1.000 | 1.000 | 0.206 | 0.778 | **0.5** | **1.00** | 667 |

## Tiêu chí chính (F so với J): 4/5
| Tiêu chí | v0.2 | v0.3 |
|---|---|---|
| 1. Nhất quán | không đạt | **ĐẠT** |
| 2. Đúng nhóm A | đạt | ĐẠT |
| 3. Thông tin nhóm B | đạt | ĐẠT |
| 4. Brier (≤ J + 0.01) | không đạt (0.224) | **KHÔNG ĐẠT** (0.200 so với ngưỡng 0.175) |
| 5. Gọn | đạt | ĐẠT |

Kết luận chính thức: **KHÔNG ĐẠT** (4/5, tăng từ 3/5 ở v0.2 và 2/5 ở v0.1).

## Tiêu chí phụ: tên quẻ có phải nguyên nhân?
**Không.**
- Brier: N 0.206, F 0.200, chênh nhau 0.006, trong ngưỡng ±0.01.
- Bỏ hẳn tên quẻ không làm ước lượng xác suất tốt hơn.

## Mô tả: nguyên nhân thật
| Nhóm | Tương quan C1 với p mô hình | \|C1 − p\| trung bình | Brier |
|---|---|---|---|
| F (v0.3) | **0.91** | 0.04 | 0.200 |
| N (v0.3) | 0.89 | 0.05 | 0.206 |
| J (JSON) | 0.74 | 0.15 | **0.165** |
| Chính mô hình | — | — | 0.186 |

- v0.3 làm người đọc **bám sát xác suất của mô hình**: đúng ý đồ thiết kế, và chính điều này giải thích vì sao độ nhất quán tăng mạnh.
- Người đọc JSON **đoán tốt hơn cả mô hình** (0.165 so với 0.186), vì họ có chuỗi 24 tháng số liệu gốc để tự hiệu chỉnh.
- Vậy khoảng cách còn lại về Brier là do ICSP **thiếu thông tin lịch sử và xu hướng**, không phải do tên quẻ.
