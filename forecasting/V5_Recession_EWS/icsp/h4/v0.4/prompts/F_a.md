# Bộ đề H4 — bạn là Agent B (bộ phận quyết định của một quỹ)
Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái kinh tế Mỹ (ngày tháng thật bị che; T−1 là tháng gần nhất).
Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.
Cuối cùng trả về MỘT mảng JSON, mỗi phần tử: {"case":"Cxx","A1":"có","A2":"...","A3":"...","A4":"...","A5":"...","A6":"...","B1":"có|không|không đủ thông tin","B2":"...","C1":35,"D1":1}

Thông điệp theo chuẩn ICSP v0.4. Đặc tả chuẩn (bản mới thay thế các điểm khác biệt của bản cũ):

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


# ICSP v0.3 — Tách lớp quyết định khỏi lớp gọi tên

Thay đổi so với v0.2 (mọi phần khác giữ như v0.1 + v0.2):

## Thứ tự và vai trò các khối
1. **`decision` (đứng đầu): lớp quyết định.**
   - `p_event_12m`: xác suất sự kiện (suy thoái) trong 12 tháng tới, do mô hình ghi ở `p_source` tính ra. **Đây là căn cứ chính thức cho xác suất.**
   - `n_danger`, `danger`: số hào và các hào đang ở trạng thái nguy hiểm (state = 1).
   - `moving`: các hào sát ngưỡng (μ trong khoảng 0.3–0.7).
   - `flips12`: số lần đổi hào trong 12 kỳ.
2. **`header`:** `code` (6 bit, hào 1→6) và `axes` (id biến theo thứ tự hào).
3. **`body`:** giá trị, khoảng cách tới ngưỡng, μ, state của từng hào (như v0.2), cùng với `levels`.
4. **`label` (đứng cuối, có thể vắng): lớp gọi tên.**
   - Gồm số quẻ và tên quẻ.
   - **Chỉ là nhãn tham khảo cho con người: không mang thông tin nào ngoài `code`, và không được dùng để điều chỉnh xác suất hay quyết định.**

## Quy tắc đọc
- Xác suất lấy từ `decision.p_event_12m`. Chỉ điều chỉnh khi các giá trị số trong `body` cho thấy lý do cụ thể.
- Tên quẻ không phải lý do.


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
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.3, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [1, 3], "moving": [3], "flips12": 7, "worsening": [], "improving": [2, 3, 4, 6]}, "header": {"code": "101000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "203000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.32, 0.32, 0.87, 1, 0], "fed_tight12": [-1.63, -3.13, 0.0, 0, -1], "cpi_yoy": [4.37, 0.37, 0.63, 1, -1], "baa_chg6": [-0.29, -0.59, 0.01, 0, -1], "sahm": [0.2, -0.3, 0.05, 0, 0], "indpro_yoy": [1.35, -1.35, 0.21, 0, -1]}, "levels": {"UNRATE": 5.4, "FEDFUNDS": 8.18, "T10Y2Y": 0.12, "BAA10YM": 1.65}}, "label": {"hexagram": 5, "name": "Địa Hỏa Minh Di", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C11
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.43, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [1, 4], "moving": [1], "flips12": 2, "worsening": [1, 4], "improving": []}, "header": {"code": "100100", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "200200"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.02, 0.02, 0.54, 1, 1], "fed_tight12": [-0.03, -1.53, 0.04, 0, 0], "cpi_yoy": [1.43, -2.57, 0.02, 0, 0], "baa_chg6": [0.61, 0.31, 0.82, 1, 1], "sahm": [0.13, -0.37, 0.02, 0, 0], "indpro_yoy": [4.87, -4.87, 0.01, 0, 0]}, "levels": {"UNRATE": 4.6, "FEDFUNDS": 5.51, "T10Y2Y": 0.14, "BAA10YM": 2.28}}, "label": {"hexagram": 9, "name": "Thuần Chấn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C10
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.13, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [], "flips12": 0, "worsening": [2], "improving": [3, 4]}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "010000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.39, -0.39, 0.24, 0, 0], "fed_tight12": [0.26, -1.24, 0.08, 0, 1], "cpi_yoy": [2.24, -1.76, 0.07, 0, -1], "baa_chg6": [-0.1, -0.4, 0.05, 0, -1], "sahm": [-0.1, -0.6, 0.0, 0, 0], "indpro_yoy": [6.18, -6.18, 0.0, 0, 0]}, "levels": {"UNRATE": 4.9, "FEDFUNDS": 5.5, "T10Y2Y": 0.43, "BAA10YM": 1.49}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C05
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.01, "p_source": "model:yield_curve_logit", "n_danger": 4, "danger": [1, 3, 5, 6], "moving": [1, 3], "flips12": 4, "worsening": [6], "improving": [1, 3, 4]}, "header": {"code": "101011", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "303022"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.04, 0.04, 0.56, 1, -1], "fed_tight12": [-2.33, -3.83, 0.0, 0, 0], "cpi_yoy": [4.37, 0.37, 0.63, 1, -1], "baa_chg6": [-0.74, -1.04, 0.0, 0, -1], "sahm": [1.5, 1.0, 1.0, 1, 0], "indpro_yoy": [-1.52, 1.52, 0.91, 1, 1]}, "levels": {"UNRATE": 6.8, "FEDFUNDS": 5.82, "T10Y2Y": 1.35, "BAA10YM": 1.62}}, "label": {"hexagram": 53, "name": "Phong Hỏa Gia Nhân", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C34
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.23, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [1], "flips12": 0, "worsening": [1, 2, 4], "improving": []}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "110100"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.24, -0.24, 0.33, 0, 1], "fed_tight12": [1.04, -0.46, 0.28, 0, 1], "cpi_yoy": [2.49, -1.51, 0.09, 0, 0], "baa_chg6": [0.12, -0.18, 0.21, 0, 1], "sahm": [0.0, -0.5, 0.01, 0, 0], "indpro_yoy": [2.97, -2.97, 0.05, 0, 0]}, "levels": {"UNRATE": 3.8, "FEDFUNDS": 2.19, "T10Y2Y": 0.29, "BAA10YM": 1.92}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C33
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.2, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [4], "flips12": 0, "worsening": [1, 3, 4], "improving": []}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "101100"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.28, -0.28, 0.3, 0, 1], "fed_tight12": [0.76, -0.74, 0.19, 0, 0], "cpi_yoy": [2.85, -1.15, 0.15, 0, 1], "baa_chg6": [0.22, -0.08, 0.35, 0, 1], "sahm": [-0.07, -0.57, 0.0, 0, 0], "indpro_yoy": [3.24, -3.24, 0.04, 0, 0]}, "levels": {"UNRATE": 3.8, "FEDFUNDS": 1.91, "T10Y2Y": 0.28, "BAA10YM": 1.9}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C35
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.33, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [1, 6], "flips12": 4, "worsening": [1, 6], "improving": [2, 4]}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "100001"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.16, -0.16, 0.38, 0, 1], "fed_tight12": [0.69, -0.81, 0.17, 0, -1], "cpi_yoy": [1.8, -2.2, 0.04, 0, 0], "baa_chg6": [0.13, -0.17, 0.22, 0, -1], "sahm": [-0.07, -0.57, 0.0, 0, 0], "indpro_yoy": [0.03, -0.03, 0.49, 0, 1]}, "levels": {"UNRATE": 3.6, "FEDFUNDS": 2.39, "T10Y2Y": 0.19, "BAA10YM": 2.23}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C14
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.81, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [1, 4], "moving": [2, 4], "flips12": 6, "worsening": [6], "improving": [2, 3, 4]}, "header": {"code": "100100", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "200301"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.41, 0.41, 0.92, 1, 0], "fed_tight12": [1.1, -0.4, 0.31, 0, -1], "cpi_yoy": [3.44, -0.56, 0.3, 0, -1], "baa_chg6": [0.4, 0.1, 0.62, 1, -1], "sahm": [0.0, -0.5, 0.01, 0, 0], "indpro_yoy": [0.99, -0.99, 0.27, 0, 1]}, "levels": {"UNRATE": 3.9, "FEDFUNDS": 6.4, "T10Y2Y": -0.11, "BAA10YM": 2.78}}, "label": {"hexagram": 9, "name": "Thuần Chấn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C16
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.01, "p_source": "model:yield_curve_logit", "n_danger": 3, "danger": [1, 5, 6], "moving": [], "flips12": 5, "worsening": [4, 5], "improving": [3]}, "header": {"code": "100011", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "200122"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.4, 0.4, 0.92, 1, 0], "fed_tight12": [-4.25, -5.75, 0.0, 0, 0], "cpi_yoy": [1.2, -2.8, 0.01, 0, -1], "baa_chg6": [0.1, -0.2, 0.18, 0, 1], "sahm": [1.63, 1.13, 1.0, 1, 1], "indpro_yoy": [-3.7, 3.7, 1.0, 1, 0]}, "levels": {"UNRATE": 5.7, "FEDFUNDS": 1.73, "T10Y2Y": 2.01, "BAA10YM": 2.83}}, "label": {"hexagram": 49, "name": "Phong Lôi Ích", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C31
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.0, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [], "flips12": 0, "worsening": [], "improving": [6]}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "000000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [1.28, -1.28, 0.02, 0, 0], "fed_tight12": [-0.08, -1.58, 0.04, 0, 0], "cpi_yoy": [1.23, -2.77, 0.02, 0, 0], "baa_chg6": [-0.14, -0.44, 0.04, 0, 0], "sahm": [-0.1, -0.6, 0.0, 0, 0], "indpro_yoy": [2.32, -2.32, 0.09, 0, -1]}, "levels": {"UNRATE": 6.9, "FEDFUNDS": 0.08, "T10Y2Y": 2.41, "BAA10YM": 2.66}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C19
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.0, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [3], "flips12": 0, "worsening": [2, 3, 4], "improving": []}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "011100"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [1.34, -1.34, 0.02, 0, 0], "fed_tight12": [0.93, -0.57, 0.24, 0, 1], "cpi_yoy": [3.62, -0.38, 0.36, 0, 1], "baa_chg6": [-0.02, -0.32, 0.08, 0, 1], "sahm": [0.0, -0.5, 0.01, 0, 0], "indpro_yoy": [2.9, -2.9, 0.05, 0, 0]}, "levels": {"UNRATE": 5.4, "FEDFUNDS": 1.93, "T10Y2Y": 1.34, "BAA10YM": 2.01}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C21
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.07, "p_source": "model:yield_curve_logit", "n_danger": 1, "danger": [2], "moving": [], "flips12": 1, "worsening": [1, 2], "improving": [3]}, "header": {"code": "010000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "120000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.36, -0.36, 0.25, 0, 1], "fed_tight12": [2.01, 0.51, 0.73, 1, 1], "cpi_yoy": [2.54, -1.46, 0.1, 0, -1], "baa_chg6": [-0.06, -0.36, 0.06, 0, 0], "sahm": [-0.07, -0.57, 0.0, 0, 0], "indpro_yoy": [4.61, -4.61, 0.01, 0, 0]}, "levels": {"UNRATE": 5.0, "FEDFUNDS": 3.04, "T10Y2Y": 0.36, "BAA10YM": 1.86}}, "label": {"hexagram": 2, "name": "Địa Thủy Sư", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C20
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.01, "p_source": "model:yield_curve_logit", "n_danger": 1, "danger": [2], "moving": [2], "flips12": 1, "worsening": [1, 2], "improving": [4]}, "header": {"code": "010000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "120000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.69, -0.69, 0.11, 0, 1], "fed_tight12": [1.79, 0.29, 0.64, 1, 1], "cpi_yoy": [3.36, -0.64, 0.28, 0, 0], "baa_chg6": [-0.4, -0.7, 0.01, 0, -1], "sahm": [-0.03, -0.53, 0.0, 0, 0], "indpro_yoy": [4.04, -4.04, 0.02, 0, 0]}, "levels": {"UNRATE": 5.2, "FEDFUNDS": 2.79, "T10Y2Y": 0.69, "BAA10YM": 1.71}}, "label": {"hexagram": 2, "name": "Địa Thủy Sư", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C30
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.0, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [], "flips12": 1, "worsening": [6], "improving": [4]}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "000001"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [1.28, -1.28, 0.02, 0, 0], "fed_tight12": [0.09, -1.41, 0.06, 0, 0], "cpi_yoy": [1.76, -2.24, 0.03, 0, 0], "baa_chg6": [-0.49, -0.79, 0.0, 0, -1], "sahm": [0.03, -0.47, 0.01, 0, 0], "indpro_yoy": [1.99, -1.99, 0.12, 0, 1]}, "levels": {"UNRATE": 7.9, "FEDFUNDS": 0.16, "T10Y2Y": 1.46, "BAA10YM": 2.91}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C26
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.47, "p_source": "model:yield_curve_logit", "n_danger": 1, "danger": [1], "moving": [], "flips12": 2, "worsening": [4], "improving": [2, 6]}, "header": {"code": "100000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "200100"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.15, 0.15, 0.71, 1, 0], "fed_tight12": [0.02, -1.48, 0.05, 0, -1], "cpi_yoy": [2.32, -1.68, 0.07, 0, 0], "baa_chg6": [0.07, -0.23, 0.15, 0, 1], "sahm": [0.13, -0.37, 0.02, 0, 0], "indpro_yoy": [2.63, -2.63, 0.07, 0, -1]}, "levels": {"UNRATE": 4.7, "FEDFUNDS": 5.26, "T10Y2Y": 0.19, "BAA10YM": 1.65}}, "label": {"hexagram": 1, "name": "Địa Lôi Phục", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C32
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.01, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [], "flips12": 1, "worsening": [2], "improving": [6]}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "010000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.82, -0.82, 0.08, 0, 0], "fed_tight12": [0.66, -0.84, 0.16, 0, 1], "cpi_yoy": [1.64, -2.36, 0.03, 0, 0], "baa_chg6": [-0.16, -0.46, 0.03, 0, 0], "sahm": [-0.03, -0.53, 0.0, 0, 0], "indpro_yoy": [1.56, -1.56, 0.17, 0, -1]}, "levels": {"UNRATE": 4.3, "FEDFUNDS": 1.04, "T10Y2Y": 0.84, "BAA10YM": 2.18}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C24
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.69, "p_source": "model:yield_curve_logit", "n_danger": 1, "danger": [1], "moving": [], "flips12": 5, "worsening": [1, 6], "improving": [2, 3]}, "header": {"code": "100000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "200001"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.15, 0.15, 0.71, 1, 1], "fed_tight12": [0.96, -0.54, 0.25, 0, -1], "cpi_yoy": [2.08, -1.92, 0.05, 0, -1], "baa_chg6": [-0.09, -0.39, 0.05, 0, 0], "sahm": [0.07, -0.43, 0.01, 0, 0], "indpro_yoy": [1.61, -1.61, 0.17, 0, 1]}, "levels": {"UNRATE": 4.6, "FEDFUNDS": 5.25, "T10Y2Y": -0.12, "BAA10YM": 1.58}}, "label": {"hexagram": 1, "name": "Địa Lôi Phục", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C15
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.48, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [1, 4], "moving": [3, 6], "flips12": 6, "worsening": [6], "improving": [2, 4]}, "header": {"code": "100100", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "200301"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.41, 0.41, 0.92, 1, 0], "fed_tight12": [0.53, -0.97, 0.13, 0, -1], "cpi_yoy": [3.72, -0.28, 0.4, 0, 0], "baa_chg6": [0.47, 0.17, 0.7, 1, -1], "sahm": [0.1, -0.4, 0.02, 0, 0], "indpro_yoy": [0.59, -0.59, 0.36, 0, 1]}, "levels": {"UNRATE": 4.2, "FEDFUNDS": 5.98, "T10Y2Y": 0.4, "BAA10YM": 2.77}}, "label": {"hexagram": 9, "name": "Thuần Chấn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C08
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.19, "p_source": "model:yield_curve_logit", "n_danger": 1, "danger": [2], "moving": [1], "flips12": 1, "worsening": [1, 2], "improving": []}, "header": {"code": "010000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "120000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.22, -0.22, 0.34, 0, 1], "fed_tight12": [2.67, 1.17, 0.91, 1, 1], "cpi_yoy": [2.86, -1.14, 0.15, 0, 0], "baa_chg6": [-0.12, -0.42, 0.04, 0, 0], "sahm": [-0.07, -0.57, 0.0, 0, 0], "indpro_yoy": [6.59, -6.59, 0.0, 0, 0]}, "levels": {"UNRATE": 5.4, "FEDFUNDS": 5.92, "T10Y2Y": 0.36, "BAA10YM": 1.38}}, "label": {"hexagram": 2, "name": "Địa Thủy Sư", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C23
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.58, "p_source": "model:yield_curve_logit", "n_danger": 3, "danger": [1, 2, 3], "moving": [1, 3], "flips12": 6, "worsening": [1], "improving": [4]}, "header": {"code": "111000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "222000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.1, 0.1, 0.64, 1, 1], "fed_tight12": [1.98, 0.48, 0.72, 1, 0], "cpi_yoy": [4.1, 0.1, 0.54, 1, 0], "baa_chg6": [-0.15, -0.45, 0.03, 0, -1], "sahm": [-0.0, -0.5, 0.01, 0, 0], "indpro_yoy": [2.2, -2.2, 0.1, 0, 0]}, "levels": {"UNRATE": 4.7, "FEDFUNDS": 5.24, "T10Y2Y": -0.03, "BAA10YM": 1.67}}, "label": {"hexagram": 7, "name": "Địa Thiên Thái", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C37
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.45, "p_source": "model:yield_curve_logit", "n_danger": 1, "danger": [6], "moving": [1], "flips12": 5, "worsening": [1, 6], "improving": [2, 4]}, "header": {"code": "000001", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "100002"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.05, -0.05, 0.46, 0, 1], "fed_tight12": [-0.36, -1.86, 0.02, 0, -1], "cpi_yoy": [1.73, -2.27, 0.03, 0, 0], "baa_chg6": [0.04, -0.26, 0.12, 0, -1], "sahm": [-0.03, -0.53, 0.0, 0, 0], "indpro_yoy": [-2.47, 2.47, 0.98, 1, 1]}, "levels": {"UNRATE": 3.6, "FEDFUNDS": 1.83, "T10Y2Y": 0.16, "BAA10YM": 2.21}}, "label": {"hexagram": 32, "name": "Sơn Địa Bác", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C07
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.0, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [], "flips12": 0, "worsening": [2], "improving": [3]}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "010000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [1.42, -1.42, 0.01, 0, 0], "fed_tight12": [0.6, -0.9, 0.14, 0, 1], "cpi_yoy": [2.36, -1.64, 0.08, 0, -1], "baa_chg6": [-0.43, -0.73, 0.0, 0, 0], "sahm": [-0.07, -0.57, 0.0, 0, 0], "indpro_yoy": [4.35, -4.35, 0.01, 0, 0]}, "levels": {"UNRATE": 6.4, "FEDFUNDS": 3.56, "T10Y2Y": 1.42, "BAA10YM": 1.55}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C03
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.32, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [1, 3], "moving": [6], "flips12": 7, "worsening": [], "improving": [2, 4, 6]}, "header": {"code": "101000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "202000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.32, 0.32, 0.87, 1, 0], "fed_tight12": [-1.58, -3.08, 0.0, 0, -1], "cpi_yoy": [4.71, 0.71, 0.74, 1, 0], "baa_chg6": [-0.29, -0.59, 0.01, 0, -1], "sahm": [0.17, -0.33, 0.03, 0, 0], "indpro_yoy": [0.46, -0.46, 0.39, 0, -1]}, "levels": {"UNRATE": 5.4, "FEDFUNDS": 8.26, "T10Y2Y": 0.06, "BAA10YM": 1.51}}, "label": {"hexagram": 5, "name": "Địa Hỏa Minh Di", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C28
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.0, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [5, 6], "moving": [], "flips12": 1, "worsening": [], "improving": []}, "header": {"code": "000011", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "000022"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [1.33, -1.33, 0.02, 0, 0], "fed_tight12": [-0.27, -1.77, 0.03, 0, 0], "cpi_yoy": [1.91, -2.09, 0.04, 0, 0], "baa_chg6": [-1.85, -2.15, 0.0, 0, 0], "sahm": [3.43, 2.93, 1.0, 1, 0], "indpro_yoy": [-5.79, 5.79, 1.0, 1, 0]}, "levels": {"UNRATE": 9.9, "FEDFUNDS": 0.12, "T10Y2Y": 2.6, "BAA10YM": 2.92}}, "label": {"hexagram": 48, "name": "Phong Địa Quan", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C40
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.99, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [1, 6], "moving": [5, 6], "flips12": 9, "worsening": [4, 5], "improving": [2, 6]}, "header": {"code": "100001", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "200113"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.93, 0.93, 1.0, 1, 0], "fed_tight12": [0.21, -1.29, 0.07, 0, -1], "cpi_yoy": [2.94, -1.06, 0.17, 0, 0], "baa_chg6": [-0.03, -0.33, 0.08, 0, 1], "sahm": [0.5, 0.0, 0.5, 0, 1], "indpro_yoy": [-0.25, 0.25, 0.59, 1, -1]}, "levels": {"UNRATE": 4.2, "FEDFUNDS": 5.33, "T10Y2Y": -0.25, "BAA10YM": 1.59}}, "label": {"hexagram": 33, "name": "Sơn Lôi Di", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C27
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.24, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [1, 4], "moving": [4], "flips12": 2, "worsening": [4, 5], "improving": [2]}, "header": {"code": "100100", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "200210"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.15, 0.15, 0.71, 1, 0], "fed_tight12": [-0.31, -1.81, 0.03, 0, -1], "cpi_yoy": [2.83, -1.17, 0.15, 0, 0], "baa_chg6": [0.36, 0.06, 0.57, 1, 1], "sahm": [0.23, -0.27, 0.06, 0, 1], "indpro_yoy": [2.77, -2.77, 0.06, 0, 0]}, "levels": {"UNRATE": 4.7, "FEDFUNDS": 4.94, "T10Y2Y": 0.51, "BAA10YM": 2.07}}, "label": {"hexagram": 9, "name": "Thuần Chấn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C18
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.0, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [], "flips12": 0, "worsening": [2, 3, 4], "improving": []}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "011100"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [1.51, -1.51, 0.01, 0, 0], "fed_tight12": [0.75, -0.75, 0.18, 0, 1], "cpi_yoy": [3.19, -0.81, 0.23, 0, 1], "baa_chg6": [0.0, -0.3, 0.1, 0, 1], "sahm": [0.0, -0.5, 0.01, 0, 0], "indpro_yoy": [3.36, -3.36, 0.03, 0, 0]}, "levels": {"UNRATE": 5.5, "FEDFUNDS": 1.76, "T10Y2Y": 1.51, "BAA10YM": 2.11}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C06
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.0, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [], "flips12": 2, "worsening": [], "improving": [3, 4]}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "000000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [1.51, -1.51, 0.01, 0, 0], "fed_tight12": [-0.13, -1.63, 0.04, 0, 0], "cpi_yoy": [2.76, -1.24, 0.14, 0, -1], "baa_chg6": [-0.19, -0.49, 0.02, 0, -1], "sahm": [-0.1, -0.6, 0.0, 0, 0], "indpro_yoy": [2.79, -2.79, 0.06, 0, 0]}, "levels": {"UNRATE": 6.7, "FEDFUNDS": 3.09, "T10Y2Y": 1.51, "BAA10YM": 1.98}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C02
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.38, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [1, 3], "moving": [6], "flips12": 7, "worsening": [3], "improving": [2, 4, 6]}, "header": {"code": "101000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "202000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.32, 0.32, 0.87, 1, 0], "fed_tight12": [-1.57, -3.07, 0.0, 0, -1], "cpi_yoy": [5.24, 1.24, 0.86, 1, 1], "baa_chg6": [-0.1, -0.4, 0.05, 0, -1], "sahm": [0.17, -0.33, 0.03, 0, 0], "indpro_yoy": [0.71, -0.71, 0.33, 0, -1]}, "levels": {"UNRATE": 5.2, "FEDFUNDS": 8.28, "T10Y2Y": -0.04, "BAA10YM": 1.62}}, "label": {"hexagram": 5, "name": "Địa Hỏa Minh Di", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C17
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.0, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [], "flips12": 5, "worsening": [3], "improving": [1, 4, 5]}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "001000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [1.73, -1.73, 0.01, 0, -1], "fed_tight12": [-0.48, -1.98, 0.02, 0, 0], "cpi_yoy": [3.03, -0.97, 0.19, 0, 1], "baa_chg6": [-0.39, -0.69, 0.01, 0, -1], "sahm": [0.17, -0.33, 0.03, 0, -1], "indpro_yoy": [2.05, -2.05, 0.11, 0, 0]}, "levels": {"UNRATE": 5.9, "FEDFUNDS": 1.25, "T10Y2Y": 2.23, "BAA10YM": 3.14}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C36
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.5, "p_source": "model:yield_curve_logit", "n_danger": 1, "danger": [6], "moving": [1], "flips12": 5, "worsening": [1, 6], "improving": [2, 4]}, "header": {"code": "000001", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "100002"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.05, -0.05, 0.46, 0, 1], "fed_tight12": [0.09, -1.41, 0.06, 0, -1], "cpi_yoy": [1.68, -2.32, 0.03, 0, 0], "baa_chg6": [-0.06, -0.36, 0.06, 0, -1], "sahm": [-0.03, -0.53, 0.0, 0, 0], "indpro_yoy": [-1.76, 1.76, 0.93, 1, 1]}, "levels": {"UNRATE": 3.5, "FEDFUNDS": 2.04, "T10Y2Y": 0.05, "BAA10YM": 2.21}}, "label": {"hexagram": 32, "name": "Sơn Địa Bác", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C12
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.91, "p_source": "model:yield_curve_logit", "n_danger": 3, "danger": [1, 2, 4], "moving": [2, 3], "flips12": 4, "worsening": [1, 2, 3, 4], "improving": []}, "header": {"code": "110100", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "221200"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.41, 0.41, 0.92, 1, 1], "fed_tight12": [1.77, 0.27, 0.63, 1, 1], "cpi_yoy": [3.73, -0.27, 0.4, 0, 1], "baa_chg6": [0.47, 0.17, 0.7, 1, 1], "sahm": [0.0, -0.5, 0.01, 0, 0], "indpro_yoy": [4.91, -4.91, 0.01, 0, 0]}, "levels": {"UNRATE": 4.0, "FEDFUNDS": 6.53, "T10Y2Y": -0.38, "BAA10YM": 2.38}}, "label": {"hexagram": 11, "name": "Lôi Trạch Quy Muội", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C38
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.4, "p_source": "model:yield_curve_logit", "n_danger": 1, "danger": [6], "moving": [1], "flips12": 4, "worsening": [1, 6], "improving": [2, 4]}, "header": {"code": "000001", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "100002"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.05, -0.05, 0.46, 0, 1], "fed_tight12": [-0.72, -2.22, 0.01, 0, -1], "cpi_yoy": [2.32, -1.68, 0.07, 0, 0], "baa_chg6": [-0.37, -0.67, 0.01, 0, -1], "sahm": [0.03, -0.47, 0.01, 0, 0], "indpro_yoy": [-2.31, 2.31, 0.97, 1, 1]}, "levels": {"UNRATE": 3.6, "FEDFUNDS": 1.55, "T10Y2Y": 0.25, "BAA10YM": 2.02}}, "label": {"hexagram": 32, "name": "Sơn Địa Bác", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C01
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.33, "p_source": "model:yield_curve_logit", "n_danger": 3, "danger": [1, 3, 6], "moving": [4, 6], "flips12": 7, "worsening": [6], "improving": [2, 3]}, "header": {"code": "101001", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "203002"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.32, 0.32, 0.87, 1, 0], "fed_tight12": [-0.31, -1.81, 0.03, 0, -1], "cpi_yoy": [4.64, 0.64, 0.72, 1, -1], "baa_chg6": [0.23, -0.07, 0.37, 0, 0], "sahm": [0.23, -0.27, 0.06, 0, 0], "indpro_yoy": [-0.05, 0.05, 0.52, 1, 1]}, "levels": {"UNRATE": 5.4, "FEDFUNDS": 8.45, "T10Y2Y": 0.06, "BAA10YM": 1.98}}, "label": {"hexagram": 37, "name": "Sơn Hỏa Bí", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C09
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.16, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [2, 4], "moving": [1, 2, 4], "flips12": 2, "worsening": [3, 4], "improving": [2]}, "header": {"code": "010100", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "031200"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.22, -0.22, 0.34, 0, 0], "fed_tight12": [1.75, 0.25, 0.62, 1, -1], "cpi_yoy": [3.04, -0.96, 0.19, 0, 1], "baa_chg6": [0.44, 0.14, 0.67, 1, 1], "sahm": [0.2, -0.3, 0.05, 0, 0], "indpro_yoy": [4.55, -4.55, 0.01, 0, 0]}, "levels": {"UNRATE": 5.6, "FEDFUNDS": 6.0, "T10Y2Y": 0.45, "BAA10YM": 1.73}}, "label": {"hexagram": 10, "name": "Lôi Thủy Giải", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C22
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.36, "p_source": "model:yield_curve_logit", "n_danger": 1, "danger": [2], "moving": [1], "flips12": 3, "worsening": [1, 3, 6], "improving": []}, "header": {"code": "010000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "121001"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [0.06, -0.06, 0.45, 0, 1], "fed_tight12": [2.0, 0.5, 0.73, 1, 0], "cpi_yoy": [3.34, -0.66, 0.27, 0, 1], "baa_chg6": [-0.01, -0.31, 0.09, 0, 0], "sahm": [0.0, -0.5, 0.01, 0, 0], "indpro_yoy": [2.57, -2.57, 0.07, 0, 1]}, "levels": {"UNRATE": 4.9, "FEDFUNDS": 4.16, "T10Y2Y": 0.06, "BAA10YM": 1.85}}, "label": {"hexagram": 2, "name": "Địa Thủy Sư", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C29
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.0, "p_source": "model:yield_curve_logit", "n_danger": 0, "danger": [], "moving": [], "flips12": 2, "worsening": [], "improving": [3, 4]}, "header": {"code": "000000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "000000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [1.28, -1.28, 0.02, 0, 0], "fed_tight12": [0.09, -1.41, 0.06, 0, 0], "cpi_yoy": [1.42, -2.58, 0.02, 0, -1], "baa_chg6": [0.08, -0.22, 0.16, 0, -1], "sahm": [0.0, -0.5, 0.01, 0, 0], "indpro_yoy": [3.37, -3.37, 0.03, 0, 0]}, "levels": {"UNRATE": 8.2, "FEDFUNDS": 0.16, "T10Y2Y": 1.28, "BAA10YM": 3.34}}, "label": {"hexagram": 0, "name": "Thuần Khôn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C39
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.99, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [1, 6], "moving": [6], "flips12": 8, "worsening": [5], "improving": [2, 6]}, "header": {"code": "100001", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "200013"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.93, 0.93, 1.0, 1, 0], "fed_tight12": [0.5, -1.0, 0.12, 0, -1], "cpi_yoy": [3.36, -0.64, 0.28, 0, 0], "baa_chg6": [-0.37, -0.67, 0.01, 0, 0], "sahm": [0.4, -0.1, 0.27, 0, 1], "indpro_yoy": [-0.18, 0.18, 0.57, 1, -1]}, "levels": {"UNRATE": 3.9, "FEDFUNDS": 5.33, "T10Y2Y": -0.33, "BAA10YM": 1.46}}, "label": {"hexagram": 33, "name": "Sơn Lôi Di", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C13
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.89, "p_source": "model:yield_curve_logit", "n_danger": 2, "danger": [1, 4], "moving": [2, 3, 4], "flips12": 5, "worsening": [1, 2, 4], "improving": [3]}, "header": {"code": "100100", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "210200"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.41, 0.41, 0.92, 1, 1], "fed_tight12": [1.3, -0.2, 0.4, 0, 1], "cpi_yoy": [3.46, -0.54, 0.31, 0, -1], "baa_chg6": [0.44, 0.14, 0.67, 1, 1], "sahm": [0.07, -0.43, 0.01, 0, 0], "indpro_yoy": [4.33, -4.33, 0.01, 0, 0]}, "levels": {"UNRATE": 3.9, "FEDFUNDS": 6.52, "T10Y2Y": -0.28, "BAA10YM": 2.55}}, "label": {"hexagram": 9, "name": "Thuần Chấn", "note": "nhãn tham khảo, không dùng để quyết định"}}
```

---
## Tình huống C25
```json
{"icsp": "0.4", "registry": "us_macro@1", "as_of": "T-1", "decision": {"p_event_12m": 0.51, "p_source": "model:yield_curve_logit", "n_danger": 1, "danger": [1], "moving": [], "flips12": 2, "worsening": [], "improving": [2]}, "header": {"code": "100000", "axes": ["curve_min18", "fed_tight12", "cpi_yoy", "baa_chg6", "sahm", "indpro_yoy"], "phase": "200000"}, "body": {"fields": ["value", "margin", "mu", "state", "dir"], "axes": {"curve_min18": [-0.15, 0.15, 0.71, 1, 0], "fed_tight12": [0.26, -1.24, 0.08, 0, -1], "cpi_yoy": [2.69, -1.31, 0.12, 0, 0], "baa_chg6": [-0.06, -0.36, 0.06, 0, 0], "sahm": [0.07, -0.43, 0.01, 0, 0], "indpro_yoy": [2.69, -2.69, 0.06, 0, 0]}, "levels": {"UNRATE": 4.6, "FEDFUNDS": 5.25, "T10Y2Y": 0.12, "BAA10YM": 1.6}}, "label": {"hexagram": 1, "name": "Địa Lôi Phục", "note": "nhãn tham khảo, không dùng để quyết định"}}
```