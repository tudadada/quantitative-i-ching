# ICSP v0.4 — Thêm hướng (Tứ Tượng) cho mỗi hào

Thay đổi so với v0.3 (mọi phần khác giữ nguyên):

## Hướng của mỗi hào
`dir` = thay đổi của μ (độ thuộc vùng nguy hiểm) trong 6 kỳ gần nhất:
- **+1:** đang xấu đi, tiến về phía nguy hiểm (Δμ > +0.05);
- **−1:** đang tốt lên (Δμ < −0.05);
- **0:** đứng yên.

## Pha Tứ Tượng (`header.phase`, 6 chữ số, hào 1 → 6)
| Số | Pha | Nghĩa |
|---|---|---|
| 0 | Thái âm | an toàn, yên hoặc đang tốt lên |
| 1 | Thiếu dương | an toàn nhưng đang xấu đi |
| 2 | Thái dương | nguy hiểm, đang xấu thêm hoặc đứng |
| 3 | Thiếu âm | nguy hiểm nhưng đang lui |

## Bổ sung vào các khối
- `decision.worsening`: các hào có dir = +1.
- `decision.improving`: các hào có dir = −1.
- `body.fields` = ["value", "margin", "mu", "state", "dir"].

Xác suất của mô hình (`decision.p_event_12m`) vẫn là căn cứ chính thức. Hướng là thông tin bổ sung để người đọc tự đánh giá xu hướng.
