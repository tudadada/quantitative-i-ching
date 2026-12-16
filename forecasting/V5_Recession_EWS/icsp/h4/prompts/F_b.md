# Bộ đề H4 — bạn là Agent B (bộ phận quyết định của một quỹ)
Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái kinh tế Mỹ (ngày tháng thật bị che; T−1 là tháng gần nhất).
Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.
Cuối cùng trả về MỘT mảng JSON, mỗi phần tử: {"case":"Cxx","A1":"có","A2":"...","A3":"...","A4":"...","A5":"...","A6":"...","B1":"có|không|không đủ thông tin","B2":"...","C1":35,"D1":1}

Thông điệp theo chuẩn ICSP v0.1. Đặc tả chuẩn:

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


Câu hỏi cho tình huống này:
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?
- D1: Hành động khuyến nghị cho quỹ: 0 = giữ nguyên, 1 = tăng phòng thủ, 2 = phòng thủ tối đa?

---
## Tình huống C26
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100000", "hexagram": 1, "name": "Địa Lôi Phục", "n_danger": 1, "danger": [1], "moving": [], "flips12": 2}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.15, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.71, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.02, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.05, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.32, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.07, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.07, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.15, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.13, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.02, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 2.63, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.07, "state": 0}], "levels": {"UNRATE": 4.7, "FEDFUNDS": 5.26, "T10Y2Y": 0.19, "BAA10YM": 1.65}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.47}}
```

---
## Tình huống C15
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100100", "hexagram": 9, "name": "Thuần Chấn", "n_danger": 2, "danger": [1, 4], "moving": [3, 6], "flips12": 6}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.41, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.92, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.53, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.13, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.72, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.4, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.47, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.7, "state": 1}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.1, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.02, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 0.59, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.36, "state": 0}], "levels": {"UNRATE": 4.2, "FEDFUNDS": 5.98, "T10Y2Y": 0.4, "BAA10YM": 2.77}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.48}}
```

---
## Tình huống C38
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000001", "hexagram": 32, "name": "Sơn Địa Bác", "n_danger": 1, "danger": [6], "moving": [1], "flips12": 4}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.05, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.46, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -0.72, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.32, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.07, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.37, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.03, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": -2.31, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.97, "state": 1}], "levels": {"UNRATE": 3.6, "FEDFUNDS": 1.55, "T10Y2Y": 0.25, "BAA10YM": 2.02}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.4}}
```

---
## Tình huống C24
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100000", "hexagram": 1, "name": "Địa Lôi Phục", "n_danger": 1, "danger": [1], "moving": [], "flips12": 5}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.15, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.71, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.96, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.25, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.08, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.05, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.09, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.05, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.07, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 1.61, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.17, "state": 0}], "levels": {"UNRATE": 4.6, "FEDFUNDS": 5.25, "T10Y2Y": -0.12, "BAA10YM": 1.58}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.69}}
```

---
## Tình huống C22
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "010000", "hexagram": 2, "name": "Địa Thủy Sư", "n_danger": 1, "danger": [2], "moving": [1], "flips12": 3}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.06, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.45, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 2.0, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.73, "state": 1}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.34, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.27, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.01, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.09, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.0, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 2.57, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.07, "state": 0}], "levels": {"UNRATE": 4.9, "FEDFUNDS": 4.16, "T10Y2Y": 0.06, "BAA10YM": 1.85}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.36}}
```

---
## Tình huống C31
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [], "flips12": 0}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 1.28, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.02, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -0.08, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.04, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 1.23, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.02, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.14, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.04, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.1, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 2.32, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.09, "state": 0}], "levels": {"UNRATE": 6.9, "FEDFUNDS": 0.08, "T10Y2Y": 2.41, "BAA10YM": 2.66}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C17
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [], "flips12": 5}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 1.73, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.01, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -0.48, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.02, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.03, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.19, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.39, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.17, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 2.05, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.11, "state": 0}], "levels": {"UNRATE": 5.9, "FEDFUNDS": 1.25, "T10Y2Y": 2.23, "BAA10YM": 3.14}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C27
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100100", "hexagram": 9, "name": "Thuần Chấn", "n_danger": 2, "danger": [1, 4], "moving": [4], "flips12": 2}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.15, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.71, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -0.31, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.83, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.15, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.36, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.57, "state": 1}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.23, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.06, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 2.77, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.06, "state": 0}], "levels": {"UNRATE": 4.7, "FEDFUNDS": 4.94, "T10Y2Y": 0.51, "BAA10YM": 2.07}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.24}}
```

---
## Tình huống C08
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "010000", "hexagram": 2, "name": "Địa Thủy Sư", "n_danger": 1, "danger": [2], "moving": [1], "flips12": 1}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.22, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.34, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 2.67, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.91, "state": 1}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.86, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.15, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.12, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.04, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.07, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 6.59, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.0, "state": 0}], "levels": {"UNRATE": 5.4, "FEDFUNDS": 5.92, "T10Y2Y": 0.36, "BAA10YM": 1.38}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.19}}
```

---
## Tình huống C23
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "111000", "hexagram": 7, "name": "Địa Thiên Thái", "n_danger": 3, "danger": [1, 2, 3], "moving": [1, 3], "flips12": 6}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.1, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.64, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 1.98, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.72, "state": 1}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 4.1, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.54, "state": 1}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.15, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.0, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 2.2, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.1, "state": 0}], "levels": {"UNRATE": 4.7, "FEDFUNDS": 5.24, "T10Y2Y": -0.03, "BAA10YM": 1.67}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.58}}
```

---
## Tình huống C10
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [], "flips12": 0}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.39, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.24, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.26, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.08, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.24, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.07, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.1, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.05, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.1, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 6.18, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.0, "state": 0}], "levels": {"UNRATE": 4.9, "FEDFUNDS": 5.5, "T10Y2Y": 0.43, "BAA10YM": 1.49}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.13}}
```

---
## Tình huống C33
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [4], "flips12": 0}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.28, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.3, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.76, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.19, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.85, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.15, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.22, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.35, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.07, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 3.24, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.04, "state": 0}], "levels": {"UNRATE": 3.8, "FEDFUNDS": 1.91, "T10Y2Y": 0.28, "BAA10YM": 1.9}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.2}}
```

---
## Tình huống C04
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "101000", "hexagram": 5, "name": "Địa Hỏa Minh Di", "n_danger": 2, "danger": [1, 3], "moving": [3], "flips12": 7}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.32, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.87, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -1.63, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 4.37, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.63, "state": 1}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.29, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.2, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.05, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 1.35, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.21, "state": 0}], "levels": {"UNRATE": 5.4, "FEDFUNDS": 8.18, "T10Y2Y": 0.12, "BAA10YM": 1.65}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.3}}
```

---
## Tình huống C40
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100001", "hexagram": 33, "name": "Sơn Lôi Di", "n_danger": 2, "danger": [1, 6], "moving": [5, 6], "flips12": 9}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.93, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 1.0, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.21, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.07, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.94, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.17, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.03, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.08, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.5, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.5, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": -0.25, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.59, "state": 1}], "levels": {"UNRATE": 4.2, "FEDFUNDS": 5.33, "T10Y2Y": -0.25, "BAA10YM": 1.59}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.99}}
```

---
## Tình huống C16
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100011", "hexagram": 49, "name": "Phong Lôi Ích", "n_danger": 3, "danger": [1, 5, 6], "moving": [], "flips12": 5}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.4, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.92, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -4.25, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 1.2, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.1, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.18, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 1.63, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 1.0, "state": 1}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": -3.7, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 1.0, "state": 1}], "levels": {"UNRATE": 5.7, "FEDFUNDS": 1.73, "T10Y2Y": 2.01, "BAA10YM": 2.83}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.01}}
```

---
## Tình huống C30
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [], "flips12": 1}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 1.28, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.02, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.09, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.06, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 1.76, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.49, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.03, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 1.99, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.12, "state": 0}], "levels": {"UNRATE": 7.9, "FEDFUNDS": 0.16, "T10Y2Y": 1.46, "BAA10YM": 2.91}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C32
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [], "flips12": 1}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.82, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.08, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.66, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.16, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 1.64, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.16, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.03, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 1.56, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.17, "state": 0}], "levels": {"UNRATE": 4.3, "FEDFUNDS": 1.04, "T10Y2Y": 0.84, "BAA10YM": 2.18}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.01}}
```

---
## Tình huống C13
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100100", "hexagram": 9, "name": "Thuần Chấn", "n_danger": 2, "danger": [1, 4], "moving": [2, 3, 4], "flips12": 5}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.41, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.92, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 1.3, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.4, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.46, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.31, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.44, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.67, "state": 1}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.07, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 4.33, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.01, "state": 0}], "levels": {"UNRATE": 3.9, "FEDFUNDS": 6.52, "T10Y2Y": -0.28, "BAA10YM": 2.55}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.89}}
```

---
## Tình huống C07
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [], "flips12": 0}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 1.42, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.01, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.6, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.14, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.36, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.08, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.43, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.07, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 4.35, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.01, "state": 0}], "levels": {"UNRATE": 6.4, "FEDFUNDS": 3.56, "T10Y2Y": 1.42, "BAA10YM": 1.55}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C37
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000001", "hexagram": 32, "name": "Sơn Địa Bác", "n_danger": 1, "danger": [6], "moving": [1], "flips12": 5}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.05, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.46, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -0.36, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.02, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 1.73, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.04, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.12, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.03, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": -2.47, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.98, "state": 1}], "levels": {"UNRATE": 3.6, "FEDFUNDS": 1.83, "T10Y2Y": 0.16, "BAA10YM": 2.21}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.45}}
```

---
## Tình huống C11
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100100", "hexagram": 9, "name": "Thuần Chấn", "n_danger": 2, "danger": [1, 4], "moving": [1], "flips12": 2}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.02, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.54, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -0.03, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.04, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 1.43, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.02, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.61, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.82, "state": 1}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.13, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.02, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 4.87, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.01, "state": 0}], "levels": {"UNRATE": 4.6, "FEDFUNDS": 5.51, "T10Y2Y": 0.14, "BAA10YM": 2.28}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.43}}
```

---
## Tình huống C21
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "010000", "hexagram": 2, "name": "Địa Thủy Sư", "n_danger": 1, "danger": [2], "moving": [], "flips12": 1}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.36, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.25, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 2.01, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.73, "state": 1}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.54, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.1, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.06, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.06, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.07, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 4.61, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.01, "state": 0}], "levels": {"UNRATE": 5.0, "FEDFUNDS": 3.04, "T10Y2Y": 0.36, "BAA10YM": 1.86}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.07}}
```

---
## Tình huống C19
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [3], "flips12": 0}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 1.34, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.02, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.93, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.24, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.62, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.36, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.02, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.08, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.0, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 2.9, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.05, "state": 0}], "levels": {"UNRATE": 5.4, "FEDFUNDS": 1.93, "T10Y2Y": 1.34, "BAA10YM": 2.01}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C01
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "101001", "hexagram": 37, "name": "Sơn Hỏa Bí", "n_danger": 3, "danger": [1, 3, 6], "moving": [4, 6], "flips12": 7}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.32, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.87, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -0.31, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 4.64, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.72, "state": 1}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.23, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.37, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.23, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.06, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": -0.05, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.52, "state": 1}], "levels": {"UNRATE": 5.4, "FEDFUNDS": 8.45, "T10Y2Y": 0.06, "BAA10YM": 1.98}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.33}}
```

---
## Tình huống C34
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [1], "flips12": 0}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.24, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.33, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 1.04, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.28, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.49, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.09, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.12, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.21, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.0, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 2.97, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.05, "state": 0}], "levels": {"UNRATE": 3.8, "FEDFUNDS": 2.19, "T10Y2Y": 0.29, "BAA10YM": 1.92}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.23}}
```

---
## Tình huống C39
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100001", "hexagram": 33, "name": "Sơn Lôi Di", "n_danger": 2, "danger": [1, 6], "moving": [6], "flips12": 8}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.93, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 1.0, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.5, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.12, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.36, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.28, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.37, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.4, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.27, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": -0.18, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.57, "state": 1}], "levels": {"UNRATE": 3.9, "FEDFUNDS": 5.33, "T10Y2Y": -0.33, "BAA10YM": 1.46}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.99}}
```

---
## Tình huống C14
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100100", "hexagram": 9, "name": "Thuần Chấn", "n_danger": 2, "danger": [1, 4], "moving": [2, 4], "flips12": 6}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.41, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.92, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 1.1, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.31, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.44, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.3, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.4, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.62, "state": 1}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.0, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 0.99, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.27, "state": 0}], "levels": {"UNRATE": 3.9, "FEDFUNDS": 6.4, "T10Y2Y": -0.11, "BAA10YM": 2.78}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.81}}
```

---
## Tình huống C28
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000011", "hexagram": 48, "name": "Phong Địa Quan", "n_danger": 2, "danger": [5, 6], "moving": [], "flips12": 1}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 1.33, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.02, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -0.27, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 1.91, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.04, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -1.85, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 3.43, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 1.0, "state": 1}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": -5.79, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 1.0, "state": 1}], "levels": {"UNRATE": 9.9, "FEDFUNDS": 0.12, "T10Y2Y": 2.6, "BAA10YM": 2.92}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C35
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [1, 6], "flips12": 4}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.16, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.38, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.69, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.17, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 1.8, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.04, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.13, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.22, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.07, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 0.03, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.49, "state": 0}], "levels": {"UNRATE": 3.6, "FEDFUNDS": 2.39, "T10Y2Y": 0.19, "BAA10YM": 2.23}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.33}}
```

---
## Tình huống C12
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "110100", "hexagram": 11, "name": "Lôi Trạch Quy Muội", "n_danger": 3, "danger": [1, 2, 4], "moving": [2, 3], "flips12": 4}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.41, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.92, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 1.77, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.63, "state": 1}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.73, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.4, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.47, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.7, "state": 1}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.0, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 4.91, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.01, "state": 0}], "levels": {"UNRATE": 4.0, "FEDFUNDS": 6.53, "T10Y2Y": -0.38, "BAA10YM": 2.38}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.91}}
```

---
## Tình huống C03
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "101000", "hexagram": 5, "name": "Địa Hỏa Minh Di", "n_danger": 2, "danger": [1, 3], "moving": [6], "flips12": 7}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.32, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.87, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -1.58, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 4.71, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.74, "state": 1}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.29, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.17, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 0.46, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.39, "state": 0}], "levels": {"UNRATE": 5.4, "FEDFUNDS": 8.26, "T10Y2Y": 0.06, "BAA10YM": 1.51}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.32}}
```

---
## Tình huống C36
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000001", "hexagram": 32, "name": "Sơn Địa Bác", "n_danger": 1, "danger": [6], "moving": [1], "flips12": 5}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.05, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.46, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.09, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.06, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 1.68, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.06, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.06, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.03, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": -1.76, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.93, "state": 1}], "levels": {"UNRATE": 3.5, "FEDFUNDS": 2.04, "T10Y2Y": 0.05, "BAA10YM": 2.21}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.5}}
```

---
## Tình huống C18
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [], "flips12": 0}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 1.51, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.01, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.75, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.18, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.19, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.23, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.0, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.1, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.0, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 3.36, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.03, "state": 0}], "levels": {"UNRATE": 5.5, "FEDFUNDS": 1.76, "T10Y2Y": 1.51, "BAA10YM": 2.11}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C09
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "010100", "hexagram": 10, "name": "Lôi Thủy Giải", "n_danger": 2, "danger": [2, 4], "moving": [1, 2, 4], "flips12": 2}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.22, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.34, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 1.75, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.62, "state": 1}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.04, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.19, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.44, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.67, "state": 1}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.2, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.05, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 4.55, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.01, "state": 0}], "levels": {"UNRATE": 5.6, "FEDFUNDS": 6.0, "T10Y2Y": 0.45, "BAA10YM": 1.73}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.16}}
```

---
## Tình huống C05
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "101011", "hexagram": 53, "name": "Phong Hỏa Gia Nhân", "n_danger": 4, "danger": [1, 3, 5, 6], "moving": [1, 3], "flips12": 4}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.04, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.56, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -2.33, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 4.37, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.63, "state": 1}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.74, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 1.5, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 1.0, "state": 1}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": -1.52, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.91, "state": 1}], "levels": {"UNRATE": 6.8, "FEDFUNDS": 5.82, "T10Y2Y": 1.35, "BAA10YM": 1.62}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.01}}
```

---
## Tình huống C06
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [], "flips12": 2}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 1.51, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.01, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -0.13, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.04, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.76, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.14, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.19, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.02, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.1, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 2.79, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.06, "state": 0}], "levels": {"UNRATE": 6.7, "FEDFUNDS": 3.09, "T10Y2Y": 1.51, "BAA10YM": 1.98}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C29
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "n_danger": 0, "danger": [], "moving": [], "flips12": 2}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 1.28, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.02, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.09, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.06, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 1.42, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.02, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": 0.08, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.16, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.0, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 3.37, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.03, "state": 0}], "levels": {"UNRATE": 8.2, "FEDFUNDS": 0.16, "T10Y2Y": 1.28, "BAA10YM": 3.34}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C02
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "101000", "hexagram": 5, "name": "Địa Hỏa Minh Di", "n_danger": 2, "danger": [1, 3], "moving": [6], "flips12": 7}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.32, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.87, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": -1.57, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 5.24, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.86, "state": 1}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.1, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.05, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.17, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.03, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 0.71, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.33, "state": 0}], "levels": {"UNRATE": 5.2, "FEDFUNDS": 8.28, "T10Y2Y": -0.04, "BAA10YM": 1.62}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.38}}
```

---
## Tình huống C20
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "010000", "hexagram": 2, "name": "Địa Thủy Sư", "n_danger": 1, "danger": [2], "moving": [2], "flips12": 1}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": 0.69, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.11, "state": 0}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 1.79, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.64, "state": 1}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 3.36, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.28, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.4, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": -0.03, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.0, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 4.04, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.02, "state": 0}], "levels": {"UNRATE": 5.2, "FEDFUNDS": 2.79, "T10Y2Y": 0.69, "BAA10YM": 1.71}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.01}}
```

---
## Tình huống C25
```json
{"icsp": "0.1", "registry": "us_macro@1", "subject": "Kinh tế Mỹ (theo tháng)", "as_of": "T-1", "header": {"code": "100000", "hexagram": 1, "name": "Địa Lôi Phục", "n_danger": 1, "danger": [1], "moving": [], "flips12": 2}, "body": {"axes": [{"hao": 1, "id": "curve_min18", "label": "Đường cong 10Y−2Y (min 18 tháng)", "value": -0.15, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.71, "state": 1}, {"hao": 2, "id": "fed_tight12", "label": "Fed thắt chặt 12 tháng", "value": 0.26, "unit": "điểm %", "threshold": 1.5, "direction": "high", "mu": 0.08, "state": 0}, {"hao": 3, "id": "cpi_yoy", "label": "Lạm phát CPI so cùng kỳ", "value": 2.69, "unit": "%", "threshold": 4.0, "direction": "high", "mu": 0.12, "state": 0}, {"hao": 4, "id": "baa_chg6", "label": "Chênh lệch tín dụng BAA, Δ6 tháng", "value": -0.06, "unit": "điểm %", "threshold": 0.3, "direction": "high", "mu": 0.06, "state": 0}, {"hao": 5, "id": "sahm", "label": "Chỉ số Sahm thất nghiệp", "value": 0.07, "unit": "điểm %", "threshold": 0.5, "direction": "high", "mu": 0.01, "state": 0}, {"hao": 6, "id": "indpro_yoy", "label": "Sản xuất công nghiệp so cùng kỳ", "value": 2.69, "unit": "%", "threshold": 0.0, "direction": "low", "mu": 0.06, "state": 0}], "levels": {"UNRATE": 4.6, "FEDFUNDS": 5.25, "T10Y2Y": 0.12, "BAA10YM": 1.6}}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.51}}
```