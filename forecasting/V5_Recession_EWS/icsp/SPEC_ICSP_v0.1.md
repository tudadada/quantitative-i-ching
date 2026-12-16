# ICSP v0.1 — I Ching State Protocol (Giao thức Trạng thái Kinh Dịch)

Một **ngôn ngữ dùng chung** để các hệ thống AI (và con người) mô tả trạng thái rủi ro của một hệ thống đa biến theo cùng một cách, so sánh được giữa các lĩnh vực.
Giống AQI (chất lượng không khí) hay CVSS (lỗ hổng bảo mật): mục tiêu là **nhất quán và so sánh được**, không phải chính xác hơn số liệu gốc.

## 1. Nguyên tắc
1. **Chia lớp** (bài học từ thử nghiệm H3): tiêu đề gọn để định tuyến/lọc; thân giữ số liệu gốc để không mất thông tin; định nghĩa nằm trong registry công khai.
2. **Tất định:** cùng dữ liệu + cùng phiên bản registry → cùng thông điệp, từng bit.
3. **Tách lõi khỏi tên gọi:** lõi là 6 bit / 64 trạng thái; tên quẻ Kinh Dịch là lớp đặt tên (bật/tắt được).
4. **Không tự dự báo:** dự báo (nếu có) đi trong trường `model` riêng, có ghi tên mô hình.

## 2. Hào và quẻ
- Một **registry** định nghĩa đúng 6 hào cho một lĩnh vực: biến, chiều nguy hiểm, ngưỡng (tâm), thang hai phía, đơn vị.
- Độ thuộc nguy hiểm μ ∈ (0,1): sigmoid bất đối xứng quanh tâm (kế thừa V3/V4); μ cao = nguy hiểm ở mọi hào.
- **Hào dương (1) = nguy hiểm** khi μ > 0.5, tức là giá trị vượt ngưỡng theo chiều nguy hiểm.
- **Hào động** khi 0.3 < μ < 0.7 (sát ngưỡng).
- **Mã quẻ**: chuỗi 6 bit viết từ hào 1 (dưới) đến hào 6 (trên); số quẻ = Σ bitᵢ·2^(i−1) ∈ [0, 63]. Quẻ dưới = hào 1–3, quẻ trên = hào 4–6.
- **Biến quẻ / chập chờn** `flips12`: tổng số lần một hào đổi trạng thái trong 12 kỳ gần nhất.

## 3. Cấu trúc thông điệp (JSON, xem `schema.json`)
```json
{
  "icsp": "0.1",
  "registry": "us_macro@1",
  "subject": "Kinh tế Mỹ",
  "as_of": "T-1",
  "header": {"code": "101001", "hexagram": 37, "name": "…", "n_danger": 3,
             "danger": [1, 3, 6], "moving": [4, 6], "flips12": 7},
  "body":   {"axes": [{"hao": 1, "id": "curve_min18", "label": "…", "value": -0.32, "unit": "%",
                       "threshold": 0.0, "direction": "low", "mu": 0.83, "state": 1}, "…"],
             "levels": {"UNRATE": 5.4, "FEDFUNDS": 8.45, "…": 0}},
  "model":  {"name": "yield_curve_logit", "p_event_12m": 0.33}
}
```
- `header`: bắt buộc. Đủ để lọc hoặc định tuyến ("mọi hệ có n_danger ≥ 3").
- `body.axes`: bắt buộc trong bản đủ lớp; chứa giá trị, ngưỡng và μ của từng hào.
- `body.levels`: tuỳ chọn, chứa các mức gốc mà registry khai báo là "nên kèm". Đây là phần sửa lỗi mất thông tin của H3.
- `model`: tuỳ chọn.

## 4. Registry
Mỗi lĩnh vực một file `registry/<domain>@<version>.json`. Đổi ngưỡng thì phải tăng phiên bản. Hai thông điệp chỉ so sánh trực tiếp được khi cùng registry và cùng phiên bản; khác lĩnh vực thì so sánh qua `n_danger` và `flips12`.

## 5. Dạng văn bản (cho LLM/người)
Bộ mã hóa xuất thêm một bản văn bản ngắn từ thông điệp JSON, tất định, theo mẫu trong `encoder.py::render_text`.

## 6. Trạng thái
v0.1 là bản thử nghiệm. Đang kiểm chứng bằng thử nghiệm H4 (AI chuyển giao cho AI) — xem `h4/PREREGISTRATION_H4.md`.
