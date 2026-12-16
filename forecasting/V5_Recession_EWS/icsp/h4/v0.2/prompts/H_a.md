# Bộ đề H4 — bạn là Agent B (bộ phận quyết định của một quỹ)
Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái kinh tế Mỹ (ngày tháng thật bị che; T−1 là tháng gần nhất).
Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.
Cuối cùng trả về MỘT mảng JSON, mỗi phần tử: {"case":"Cxx","A1":"có","A2":"...","A3":"...","A4":"...","A5":"...","A6":"...","B1":"có|không|không đủ thông tin","B2":"...","C1":35,"D1":1}

Thông điệp theo chuẩn ICSP v0.2. Đặc tả chuẩn:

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


# ICSP v0.2 — I Ching State Protocol (Giao thức Trạng thái Kinh Dịch)

Thay đổi so với v0.1 (từ thử nghiệm H4, xem `h4/RESULTS_H4.md`). Mọi phần không nhắc lại giữ như `SPEC_ICSP_v0.1.md`.

## Sửa lỗi 1 — Tiêu đề tự mô tả
`header.axes` = danh sách `id` của 6 hào theo thứ tự hào 1 → 6. Chỉ đọc tiêu đề cũng biết bit thứ i ứng với biến nào.
Định nghĩa đầy đủ (nhãn, đơn vị, ngưỡng, chiều) nằm trong registry; bên gửi chỉ cần gửi registry **một lần** cho mỗi phiên làm việc (bản "thẻ registry").

## Sửa lỗi 2 — `state` là căn cứ chính thức, giá trị hiển thị không được trái với `state`
- `state = 1` khi giá trị vượt ngưỡng theo chiều nguy hiểm, **đúng ngưỡng thì `state = 0`**. Giá trị được khử nhiễu dấu phẩy động (làm tròn 10 chữ số) trước khi so.
- Giá trị hiển thị được làm tròn ít nhất 2 chữ số; nếu bản làm tròn trái với `state` (ví dụ 0.4999 → "0.50"), tự tăng số chữ số cho tới khi khớp.
- Thêm `margin` = khoảng cách có dấu tới ngưỡng; **dương = phía nguy hiểm**, âm = phía an toàn, 0 = đúng ngưỡng.

## Sửa lỗi 3 — Gọn
- Thông điệp không mang nhãn và đơn vị (nằm trong registry).
- `body.axes` dùng dạng mảng theo `body.fields = ["value", "margin", "mu", "state"]`:
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1",
 "header": {"code": "100001", "hexagram": 33, "name": "…",
            "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"],
            "n_danger": 2, "danger": [1, 6], "moving": [5, 6], "flips12": 0},
 "body": {"fields": ["value", "margin", "mu", "state"],
          "axes": {"curve_min18": [-0.93, 0.93, 1.0, 1], "…": []},
          "levels": {"UNRATE": 4.2}},
 "model": {"name": "yield_curve_logit", "p_event_12m": 0.99}}
```
Độ dài thông điệp đủ lớp giảm khoảng 52% so với v0.1 (626 so với 1301 ký tự, trung bình trên 586 tháng; `tests/test_icsp_v02.py`).


Registry us_macro@1 — Kinh tế Mỹ (theo tháng):
  hào 1 · curve_min18 = Đường cong 10Y−2Y (min 18 tháng) (%); state=1 khi giá trị < 0
  hào 2 · fed_tight12 = Fed thắt chặt 12 tháng (điểm %); state=1 khi giá trị > 1.5
  hào 3 · cpi_yoy = Lạm phát CPI so cùng kỳ (%); state=1 khi giá trị > 4
  hào 4 · baa_chg6 = Chênh lệch tín dụng BAA, Δ6 tháng (điểm %); state=1 khi giá trị > 0.3
  hào 5 · sahm = Chỉ số Sahm thất nghiệp (điểm %); state=1 khi giá trị > 0.5
  hào 6 · indpro_yoy = Sản xuất công nghiệp so cùng kỳ (%); state=1 khi giá trị < 0
  level UNRATE = Tỉ lệ thất nghiệp (%)
  level FEDFUNDS = Lãi suất Fed (%)
  level T10Y2Y = Chênh lệch 10Y−2Y hiện tại (%)
  level BAA10YM = Chênh lệch BAA−10Y hiện tại (%)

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
## Tình huống C04
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "101000", "hexagram": 5, "name": "Địa Hỏa Minh Di", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [1, 3], "moving": [3], "flips12": 7}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.3}}
```

---
## Tình huống C15
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100100", "hexagram": 9, "name": "Thuần Chấn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [1, 4], "moving": [3, 6], "flips12": 6}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.48}}
```

---
## Tình huống C06
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [], "flips12": 2}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C05
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "101011", "hexagram": 53, "name": "Phong Hỏa Gia Nhân", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 4, "danger": [1, 3, 5, 6], "moving": [1, 3], "flips12": 4}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.01}}
```

---
## Tình huống C21
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "010000", "hexagram": 2, "name": "Địa Thủy Sư", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 1, "danger": [2], "moving": [], "flips12": 1}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.07}}
```

---
## Tình huống C33
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [4], "flips12": 0}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.2}}
```

---
## Tình huống C11
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100100", "hexagram": 9, "name": "Thuần Chấn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [1, 4], "moving": [1], "flips12": 2}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.43}}
```

---
## Tình huống C09
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "010100", "hexagram": 10, "name": "Lôi Thủy Giải", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [2, 4], "moving": [1, 2, 4], "flips12": 2}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.16}}
```

---
## Tình huống C13
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100100", "hexagram": 9, "name": "Thuần Chấn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [1, 4], "moving": [2, 3, 4], "flips12": 5}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.89}}
```

---
## Tình huống C02
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "101000", "hexagram": 5, "name": "Địa Hỏa Minh Di", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [1, 3], "moving": [6], "flips12": 7}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.38}}
```

---
## Tình huống C38
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000001", "hexagram": 32, "name": "Sơn Địa Bác", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 1, "danger": [6], "moving": [1], "flips12": 4}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.4}}
```

---
## Tình huống C01
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "101001", "hexagram": 37, "name": "Sơn Hỏa Bí", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 3, "danger": [1, 3, 6], "moving": [4, 6], "flips12": 7}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.33}}
```

---
## Tình huống C19
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [3], "flips12": 0}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C37
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000001", "hexagram": 32, "name": "Sơn Địa Bác", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 1, "danger": [6], "moving": [1], "flips12": 5}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.45}}
```

---
## Tình huống C34
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [1], "flips12": 0}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.23}}
```

---
## Tình huống C30
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [], "flips12": 1}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C36
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000001", "hexagram": 32, "name": "Sơn Địa Bác", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 1, "danger": [6], "moving": [1], "flips12": 5}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.5}}
```

---
## Tình huống C14
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100100", "hexagram": 9, "name": "Thuần Chấn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [1, 4], "moving": [2, 4], "flips12": 6}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.81}}
```

---
## Tình huống C26
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100000", "hexagram": 1, "name": "Địa Lôi Phục", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 1, "danger": [1], "moving": [], "flips12": 2}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.47}}
```

---
## Tình huống C17
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [], "flips12": 5}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C10
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [], "flips12": 0}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.13}}
```

---
## Tình huống C32
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [], "flips12": 1}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.01}}
```

---
## Tình huống C35
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [1, 6], "flips12": 4}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.33}}
```

---
## Tình huống C18
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [], "flips12": 0}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C24
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100000", "hexagram": 1, "name": "Địa Lôi Phục", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 1, "danger": [1], "moving": [], "flips12": 5}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.69}}
```

---
## Tình huống C27
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100100", "hexagram": 9, "name": "Thuần Chấn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [1, 4], "moving": [4], "flips12": 2}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.24}}
```

---
## Tình huống C16
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100011", "hexagram": 49, "name": "Phong Lôi Ích", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 3, "danger": [1, 5, 6], "moving": [], "flips12": 5}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.01}}
```

---
## Tình huống C03
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "101000", "hexagram": 5, "name": "Địa Hỏa Minh Di", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [1, 3], "moving": [6], "flips12": 7}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.32}}
```

---
## Tình huống C25
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100000", "hexagram": 1, "name": "Địa Lôi Phục", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 1, "danger": [1], "moving": [], "flips12": 2}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.51}}
```

---
## Tình huống C08
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "010000", "hexagram": 2, "name": "Địa Thủy Sư", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 1, "danger": [2], "moving": [1], "flips12": 1}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.19}}
```

---
## Tình huống C40
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100001", "hexagram": 33, "name": "Sơn Lôi Di", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [1, 6], "moving": [5, 6], "flips12": 9}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.99}}
```

---
## Tình huống C39
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "100001", "hexagram": 33, "name": "Sơn Lôi Di", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [1, 6], "moving": [6], "flips12": 8}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.99}}
```

---
## Tình huống C22
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "010000", "hexagram": 2, "name": "Địa Thủy Sư", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 1, "danger": [2], "moving": [1], "flips12": 3}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.36}}
```

---
## Tình huống C29
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [], "flips12": 2}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C28
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000011", "hexagram": 48, "name": "Phong Địa Quan", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 2, "danger": [5, 6], "moving": [], "flips12": 1}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C07
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [], "flips12": 0}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C12
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "110100", "hexagram": 11, "name": "Lôi Trạch Quy Muội", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 3, "danger": [1, 2, 4], "moving": [2, 3], "flips12": 4}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.91}}
```

---
## Tình huống C31
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "000000", "hexagram": 0, "name": "Thuần Khôn", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 0, "danger": [], "moving": [], "flips12": 0}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.0}}
```

---
## Tình huống C23
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "111000", "hexagram": 7, "name": "Địa Thiên Thái", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 3, "danger": [1, 2, 3], "moving": [1, 3], "flips12": 6}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.58}}
```

---
## Tình huống C20
```json
{"icsp": "0.2", "registry": "us_macro@1", "as_of": "T-1", "header": {"code": "010000", "hexagram": 2, "name": "Địa Thủy Sư", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "n_danger": 1, "danger": [2], "moving": [2], "flips12": 1}, "model": {"name": "yield_curve_logit", "p_event_12m": 0.01}}
```