# Kết quả H6: ICSP v0.5 trên bơm SKAB (8 cảm biến, 2 mạng 4 tầng) — 2026-11-29

Tiền đăng ký: `PREREGISTRATION_H6.md`. 6 người đọc agent-X độc lập, đáp án giấu trong lúc làm bài.

| Nhóm | A1–A4 đúng | A5 (đọc cấu trúc) | Brier | AUC của C1 | \|ΔC1\| giữa 2 người | D1 trùng | Tương quan C1 với p | Độ dài |
|---|---|---|---|---|---|---|---|---|
| J (JSON 12 điểm) | 1.000 | 1.000 | **0.151** | **0.848** | 3.375 điểm % | 0.675 | 0.981 | 1164 |
| F (ICSP v0.5 đủ lớp) | 1.000 | 1.000 | 0.160 | 0.837 | **1.375** | **0.725** | 0.988 | **943** |
| H (v0.5 không body) | 1.000 | 1.000 | 0.220 | 0.736 | 0.000 | 0.875 | 0.873 | 545 |

Mô hình bên gửi trên 40 ca: AUC 0.807, Brier 0.170.

## Tiêu chí (F so với J): 5/5, **ĐẠT**
| Tiêu chí | Kết quả | Chi tiết |
|---|---|---|
| 1. Nhất quán | ĐẠT, **đúng sát ngưỡng** | \|ΔC1\| giảm đúng 2.0 điểm % (tổng 135 so với 55 trên 40 ca); D1 trùng 0.725 ≥ 0.675 |
| 2. Đúng A1–A4 | ĐẠT | 100% |
| 3. Đọc cấu trúc 2 mạng | ĐẠT | 100% |
| 4. Brier | ĐẠT | 0.160 ≤ 0.151 + 0.01 |
| 5. Gọn | ĐẠT | 943 < 1164 ký tự (81%) |

**Ghi chú minh bạch:**
- Bộ chấm ban đầu báo tiêu chí 1 KHÔNG ĐẠT, do lỗi dấu phẩy động: 3.375 − 1.375 tính ra 1.9999999999999984.
- Theo đúng lời tiền đăng ký ("nhỏ hơn ít nhất 2 điểm %"), mức giảm đúng 2.0 là đạt.
- Bộ chấm đã được sửa (làm tròn 6 chữ số trước khi so). Tiêu chí 1 đạt **đúng tại ngưỡng**, nên đây là kết quả sát biên.

## Nhận xét
- **Lần đầu tiên ICSP đạt cả 5 tiêu chí**, và ở một lĩnh vực khác hẳn kinh tế vĩ mô, với cấu trúc nhiều mạng.
- **Brier đạt lần này vì mô hình bên gửi đã tốt** (0.170). Người đọc ICSP bám sát xác suất mô hình (lệch ≈ 0.03) và còn hiệu chỉnh tốt hơn mô hình một chút (0.160). Điều này khớp với chẩn đoán từ H4 v0.4: chất lượng xác suất phụ thuộc mô hình bên gửi.
- **Cần giữ `body`.** Bỏ khối `body` (nhóm H) làm Brier xấu đi rõ (0.220): con số z cụ thể giúp người đọc hiệu chỉnh.
- **D1 trùng thấp ở mọi nhóm** (0.68–0.88): ở lĩnh vực máy bơm, quy tắc hành động chưa được định nghĩa. Đây là chỗ cần "bảng hành động" trong từ điển, như AQI.
- **Giới hạn:** chỉ 40 ca, người đọc đều là agent-X, và tiêu chí 1 đạt sát ngưỡng.
