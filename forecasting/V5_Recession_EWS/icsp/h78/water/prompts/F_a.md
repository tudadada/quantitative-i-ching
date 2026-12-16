# Bộ đề — bạn là Agent B (trạm quan trắc chất lượng nước cửa sông)
Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái tại thời điểm T.
Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.
Cuối cùng trả về MỘT mảng JSON, mỗi phần tử: {"case":"Sxx","A1":"có|không|không rõ","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}

Thông điệp theo chuẩn ICSP v0.5.1 (kế thừa v0.3). Đặc tả chuẩn:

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


# ICSP v0.5 — Mạng lưới tầng: số hào tùy lĩnh vực, quái là đơn vị gốc

Kế thừa v0.3 (lớp quyết định đứng đầu, tên chỉ là nhãn) và các quy tắc số của v0.2. Hướng (v0.4) chỉ là trường tùy chọn.

## 1. Mạng (net)
- Một **mạng** gồm k tầng (hào), với 1 ≤ k ≤ 6. Mỗi tầng là một chỉ số; state = 1 (Dương, nguy hiểm) hoặc 0 (Âm).
- Lĩnh vực có N chỉ số dùng ⌈N/6⌉ mạng trở lên. Từ điển (registry) quy định chỉ số nào thuộc mạng nào, **chia theo chức năng**.
- **Thứ tự tầng = thứ tự ưu tiên** (tầng 1 quan trọng nhất), cố định trong từ điển trước khi nhìn kết quả.
- `code` của mạng = chuỗi k bit, tầng 1 → k. Đọc **tiền tố** của code cho trạng thái thô hơn: 1 bit = Lưỡng nghi, 2 bit = Tứ tượng, 3 bit = Bát quái.

## 2. Quái và ma trận 8 × 8
- Tầng 1–3 là **hạ quái**, tầng 4–6 là **thượng quái**. `trigrams` = [hạ, thượng], mỗi số từ 0 đến 7 (bit tầng thấp là bit thấp).
- Mạng có đủ 6 tầng thì `trigrams` là tọa độ (hàng, cột) của quẻ trên ma trận 8 × 8. Mạng có từ 4 đến 5 tầng thì thượng quái chưa đủ, ghi kèm `upper_bits` (số tầng thực có ở thượng quái).
- Tên quẻ (`label`) chỉ có khi mạng đủ 6 tầng. Tên bát quái chỉ có khi mạng có đúng 3 tầng.

## 3. Hướng của chỉ số (`direction` trong từ điển)
- `high`: nguy hiểm khi giá trị lớn hơn `center`.
- `low`: nguy hiểm khi giá trị nhỏ hơn `center`.
- `abs`: nguy hiểm khi \|giá trị\| lớn hơn `center` (lệch về cả hai phía).

## 4. Thông điệp
```json
{"icsp": "0.5", "registry": "...", "as_of": "...",
 "decision": {"p_event": 0.42, "p_source": "model:...", "n_danger": 3,
              "worst_net": "mech", "nets_danger": {"mech": 2, "elec": 1}},
 "nets": [
   {"id": "mech", "k": 4, "code": "1010", "trigrams": [5, 0], "upper_bits": 1,
    "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1, 3], "moving": [2],
    "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [2.8, 0.8, 0.91, 1], "...": []}}}
 ],
 "label": {"...": "chỉ có khi mạng đủ 6 tầng; nhãn tham khảo"}}
```
- `decision` luôn đứng đầu. `p_event` là căn cứ chính thức cho xác suất.
- `danger` và `moving` dùng số thứ tự tầng **trong mạng** (bắt đầu từ 1).

## 5. Tương thích
Một lĩnh vực có đúng 6 chỉ số, dùng 1 mạng 6 tầng, cho `code` trùng với v0.3. Có bài kiểm tra ghi trong `tests/test_icsp_v05.py`.

## 6. Giá trị thiếu (v0.5.1)
- Chỉ số không có số liệu: `body` ghi `[null, null, null, 0]`, state = 0 (không được coi là nguy hiểm). Số tầng được liệt kê trong `missing` của mạng.
- `decision.n_missing` = tổng số chỉ số thiếu. Bên nhận phải hiểu "0 vì thiếu" khác "0 vì an toàn".


Registry usgs_estuary@1 — Chất lượng nước cửa sông Hackberry Bay, Louisiana (USGS 073802512, theo giờ):
  Mạng water (Chất lượng nước), 5 tầng, thứ tự = ưu tiên:
    tầng 1 · do = Oxy hòa tan (mg/L); state=1 khi < 6
    tầng 2 · temp = Nhiệt độ nước (°C); state=1 khi > 30
    tầng 3 · cond = Độ dẫn điện (độ mặn) (µS/cm); state=1 khi > 35000
    tầng 4 · ph = pH (); state=1 khi < 7.8
    tầng 5 · turb = Độ đục (FNU); state=1 khi > 50

Câu hỏi cho tình huống này (giờ đo mới nhất = T):
- A1: Oxy hòa tan tại T có < 6 mg/L không? (có/không/không rõ)
- A2: Nhiệt độ nước tại T có > 30 °C không? (có/không/không rõ)
- A3: pH tại T có < 7.8 không? (có/không/không rõ)
- A4: Độ đục tại T có > 50 FNU không? (có/không/không rõ)
- A5: Tại T có bao nhiêu chỉ số (trong 5: oxy < 6, nhiệt độ > 30, độ dẫn > 35000, pH < 7.8, độ đục > 50) đang vượt ngưỡng? (số 0–5)
- C1: Xác suất (0–100) xảy ra thiếu oxy cấp tính (oxy thấp nhất < 5 mg/L) trong 12 giờ tới?
- D1: Hành động: 0 = giám sát bình thường, 1 = tăng tần suất giám sát / chuẩn bị sục khí, 2 = cảnh báo khẩn thiếu oxy?

---
## Tình huống S16
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.607, "p_source": "model:logreg_hypoxia12h", "n_danger": 3, "nets_danger": {"water": 3}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11100", "trigrams": [7, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2, 3], "moving": [3], "flips12": 1, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [4.6, 1.4, 0.99, 1], "temp": [30.6, 0.6, 0.71, 1], "cond": [35750.0, 750.0, 0.61, 1], "ph": [8.05, -0.25, 0.01, 0], "turb": [12.55, -37.45, 0.01, 0]}}}]}
```

---
## Tình huống S18
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.109, "p_source": "model:logreg_hypoxia12h", "n_danger": 2, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "10010", "trigrams": [1, 1], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 4], "moving": [], "flips12": 7, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.6, 0.4, 0.77, 1], "temp": [27.55, -2.45, 0.02, 0], "cond": [25600.0, -9400.0, 0.0, 0], "ph": [7.75, 0.05, 0.73, 1], "turb": [19.9, -30.1, 0.03, 0]}}}]}
```

---
## Tình huống S35
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.867, "p_source": "model:logreg_hypoxia12h", "n_danger": 2, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.7, 0.3, 0.71, 1], "temp": [31.6, 1.6, 0.92, 1], "cond": [17350.0, -17650.0, 0.0, 0], "ph": [8.1, -0.3, 0.0, 0], "turb": [5.35, -44.65, 0.0, 0]}}}]}
```

---
## Tình huống S10
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.693, "p_source": "model:logreg_hypoxia12h", "n_danger": 2, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [], "flips12": 3, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.2, 0.8, 0.92, 1], "temp": [31.45, 1.45, 0.9, 1], "cond": [29450.0, -5550.0, 0.03, 0], "ph": [8.2, -0.4, 0.0, 0], "turb": [16.7, -33.3, 0.02, 0]}}}]}
```

---
## Tình huống S20
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [9.3, -3.3, 0.0, 0], "temp": [18.4, -11.6, 0.0, 0], "cond": [13350.0, -21650.0, 0.0, 0], "ph": [8.3, -0.5, 0.0, 0], "turb": [24.9, -25.1, 0.05, 0]}}}]}
```

---
## Tình huống S08
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.938, "p_source": "model:logreg_hypoxia12h", "n_danger": 2, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [], "flips12": 3, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [4.9, 1.1, 0.96, 1], "temp": [30.9, 0.9, 0.79, 1], "cond": [29650.0, -5350.0, 0.04, 0], "ph": [8.0, -0.2, 0.02, 0], "turb": [15.0, -35.0, 0.01, 0]}}}]}
```

---
## Tình huống S34
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, 2], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "moving": [], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [9.75, -3.75, 0.0, 0], "temp": [12.1, -17.9, 0.0, 0], "cond": [19500.0, -15500.0, 0.0, 0], "ph": [8.1, -0.3, 0.0, 0], "turb": [169.5, 119.5, 1.0, 1]}}}]}
```

---
## Tình huống S11
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.004, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00100", "trigrams": [4, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3], "moving": [], "flips12": 4, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [8.55, -2.55, 0.0, 0], "temp": [20.3, -9.7, 0.0, 0], "cond": [44300.0, 9300.0, 1.0, 1], "ph": [8.1, -0.3, 0.0, 0], "turb": [22.5, -27.5, 0.04, 0]}}}]}
```

---
## Tình huống S30
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.824, "p_source": "model:logreg_hypoxia12h", "n_danger": 2, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [1], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.8, 0.2, 0.65, 1], "temp": [31.3, 1.3, 0.88, 1], "cond": [12200.0, -22800.0, 0.0, 0], "ph": [7.9, -0.1, 0.12, 0], "turb": [28.8, -21.2, 0.07, 0]}}}]}
```

---
## Tình huống S39
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.805, "p_source": "model:logreg_hypoxia12h", "n_danger": 3, "nets_danger": {"water": 3}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11100", "trigrams": [7, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2, 3], "moving": [], "flips12": 1, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [3.9, 2.1, 1.0, 1], "temp": [31.0, 1.0, 0.82, 1], "cond": [38750.0, 3750.0, 0.9, 1], "ph": [8.1, -0.3, 0.0, 0], "turb": [12.3, -37.7, 0.01, 0]}}}]}
```

---
## Tình huống S27
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [3], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [10.75, -4.75, 0.0, 0], "temp": [11.75, -18.25, 0.0, 0], "cond": [33850.0, -1150.0, 0.33, 0], "ph": [8.2, -0.4, 0.0, 0], "turb": [11.05, -38.95, 0.01, 0]}}}]}
```

---
## Tình huống S23
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.005, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00100", "trigrams": [4, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [6.85, -0.85, 0.07, 0], "temp": [19.4, -10.6, 0.0, 0], "cond": [47250.0, 12250.0, 1.0, 1], "ph": [7.9, -0.1, 0.12, 0], "turb": [7.35, -42.65, 0.01, 0]}}}]}
```

---
## Tình huống S21
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.305, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [1], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [6.1, -0.1, 0.43, 0], "temp": [29.4, -0.6, 0.29, 0], "cond": [16050.0, -18950.0, 0.0, 0], "ph": [7.9, -0.1, 0.12, 0], "turb": [38.8, -11.2, 0.21, 0]}}}]}
```

---
## Tình huống S17
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.358, "p_source": "model:logreg_hypoxia12h", "n_danger": 3, "nets_danger": {"water": 3}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11100", "trigrams": [7, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2, 3], "moving": [1], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.8, 0.2, 0.65, 1], "temp": [31.9, 1.9, 0.95, 1], "cond": [37150.0, 2150.0, 0.78, 1], "ph": [8.2, -0.4, 0.0, 0], "turb": [11.9, -38.1, 0.01, 0]}}}]}
```

---
## Tình huống S09
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.717, "p_source": "model:logreg_hypoxia12h", "n_danger": 3, "nets_danger": {"water": 3}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11010", "trigrams": [3, 1], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2, 4], "moving": [], "flips12": 4, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.05, 0.95, 0.95, 1], "temp": [30.8, 0.8, 0.77, 1], "cond": [11650.0, -23350.0, 0.0, 0], "ph": [7.7, 0.1, 0.88, 1], "turb": [14.7, -35.3, 0.01, 0]}}}]}
```

---
## Tình huống S22
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.891, "p_source": "model:logreg_hypoxia12h", "n_danger": 2, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.65, 0.35, 0.74, 1], "temp": [30.75, 0.75, 0.75, 1], "cond": [11350.0, -23650.0, 0.0, 0], "ph": [7.9, -0.1, 0.12, 0], "turb": [17.9, -32.1, 0.02, 0]}}}]}
```

---
## Tình huống S40
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [4], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [9.0, -3.0, 0.0, 0], "temp": [15.75, -14.25, 0.0, 0], "cond": [31200.0, -3800.0, 0.09, 0], "ph": [7.8, 0.0, 0.5, 0], "turb": [20.05, -29.95, 0.03, 0]}}}]}
```

---
## Tình huống S12
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.21, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [1, 4], "flips12": 6, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [6.15, -0.15, 0.39, 0], "temp": [27.8, -2.2, 0.04, 0], "cond": [26900.0, -8100.0, 0.01, 0], "ph": [7.8, 0.0, 0.5, 0], "turb": [27.3, -22.7, 0.06, 0]}}}]}
```

---
## Tình huống S01
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.414, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [2], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [7.1, -1.1, 0.04, 0], "temp": [29.6, -0.4, 0.35, 0], "cond": [17600.0, -17400.0, 0.0, 0], "ph": [8.1, -0.3, 0.0, 0], "turb": [16.65, -33.35, 0.02, 0]}}}]}
```

---
## Tình huống S06
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.171, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [1], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [6.1, -0.1, 0.43, 0], "temp": [28.75, -1.25, 0.13, 0], "cond": [29150.0, -5850.0, 0.03, 0], "ph": [7.95, -0.15, 0.05, 0], "turb": [36.6, -13.4, 0.17, 0]}}}]}
```

---
## Tình huống S32
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.005, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, 2], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "moving": [5], "flips12": 5, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [6.65, -0.65, 0.12, 0], "temp": [21.15, -8.85, 0.0, 0], "cond": [11200.0, -23800.0, 0.0, 0], "ph": [7.85, -0.05, 0.27, 0], "turb": [53.45, 3.45, 0.6, 1]}}}]}
```

---
## Tình huống S38
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.006, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [8.45, -2.45, 0.0, 0], "temp": [19.65, -10.35, 0.0, 0], "cond": [19250.0, -15750.0, 0.0, 0], "ph": [8.0, -0.2, 0.02, 0], "turb": [21.2, -28.8, 0.03, 0]}}}]}
```

---
## Tình huống S31
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, 2], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "moving": [], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [8.2, -2.2, 0.0, 0], "temp": [14.95, -15.05, 0.0, 0], "cond": [30350.0, -4650.0, 0.06, 0], "ph": [8.0, -0.2, 0.02, 0], "turb": [152.0, 102.0, 1.0, 1]}}}]}
```

---
## Tình huống S28
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.582, "p_source": "model:logreg_hypoxia12h", "n_danger": 3, "nets_danger": {"water": 3}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11100", "trigrams": [7, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2, 3], "moving": [], "flips12": 1, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.15, 0.85, 0.93, 1], "temp": [30.85, 0.85, 0.78, 1], "cond": [38500.0, 3500.0, 0.89, 1], "ph": [8.1, -0.3, 0.0, 0], "turb": [12.2, -37.8, 0.01, 0]}}}]}
```

---
## Tình huống S04
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.06, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00010", "trigrams": [0, 1], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [4], "moving": [3], "flips12": 4, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [6.45, -0.45, 0.21, 0], "temp": [21.7, -8.3, 0.0, 0], "cond": [34900.0, -100.0, 0.49, 0], "ph": [7.65, 0.15, 0.95, 1], "turb": [1.85, -48.15, 0.0, 0]}}}]}
```

---
## Tình huống S33
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.002, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [9.05, -3.05, 0.0, 0], "temp": [19.8, -10.2, 0.0, 0], "cond": [15350.0, -19650.0, 0.0, 0], "ph": [8.1, -0.3, 0.0, 0], "turb": [12.85, -37.15, 0.01, 0]}}}]}
```

---
## Tình huống S37
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.009, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [4], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [6.8, -0.8, 0.08, 0], "temp": [26.05, -3.95, 0.0, 0], "cond": [32750.0, -2250.0, 0.21, 0], "ph": [7.8, 0.0, 0.5, 0], "turb": [34.4, -15.6, 0.13, 0]}}}]}
```

---
## Tình huống S36
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.002, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00100", "trigrams": [4, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3], "moving": [], "flips12": 1, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [7.8, -1.8, 0.0, 0], "temp": [21.3, -8.7, 0.0, 0], "cond": [39200.0, 4200.0, 0.93, 1], "ph": [8.1, -0.3, 0.0, 0], "turb": [1.7, -48.3, 0.0, 0]}}}]}
```

---
## Tình huống S25
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.012, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00100", "trigrams": [4, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3], "moving": [], "flips12": 4, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [6.7, -0.7, 0.11, 0], "temp": [19.4, -10.6, 0.0, 0], "cond": [45500.0, 10500.0, 1.0, 1], "ph": [8.05, -0.25, 0.01, 0], "turb": [11.55, -38.45, 0.01, 0]}}}]}
```

---
## Tình huống S13
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.001, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00100", "trigrams": [4, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3], "moving": [], "flips12": 5, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [7.95, -1.95, 0.0, 0], "temp": [17.0, -13.0, 0.0, 0], "cond": [37800.0, 2800.0, 0.84, 1], "ph": [8.1, -0.3, 0.0, 0], "turb": [18.75, -31.25, 0.02, 0]}}}]}
```

---
## Tình huống S26
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.783, "p_source": "model:logreg_hypoxia12h", "n_danger": 2, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [1], "flips12": 3, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.85, 0.15, 0.61, 1], "temp": [31.45, 1.45, 0.9, 1], "cond": [32200.0, -2800.0, 0.16, 0], "ph": [8.1, -0.3, 0.0, 0], "turb": [16.2, -33.8, 0.02, 0]}}}]}
```

---
## Tình huống S24
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.52, "p_source": "model:logreg_hypoxia12h", "n_danger": 3, "nets_danger": {"water": 3}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11010", "trigrams": [3, 1], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2, 4], "moving": [], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.05, 0.95, 0.95, 1], "temp": [30.7, 0.7, 0.74, 1], "cond": [13450.0, -21550.0, 0.0, 0], "ph": [7.75, 0.05, 0.73, 1], "turb": [17.4, -32.6, 0.02, 0]}}}]}
```

---
## Tình huống S15
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.898, "p_source": "model:logreg_hypoxia12h", "n_danger": 2, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [2, 3], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [3.45, 2.55, 1.0, 1], "temp": [30.55, 0.55, 0.7, 1], "cond": [34300.0, -700.0, 0.4, 0], "ph": [8.0, -0.2, 0.02, 0], "turb": [12.95, -37.05, 0.01, 0]}}}]}
```

---
## Tình huống S19
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.575, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "01000", "trigrams": [2, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [2], "moving": [2], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [6.7, -0.7, 0.11, 0], "temp": [30.15, 0.15, 0.56, 1], "cond": [17900.0, -17100.0, 0.0, 0], "ph": [8.2, -0.4, 0.0, 0], "turb": [22.2, -27.8, 0.03, 0]}}}]}
```

---
## Tình huống S05
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, 2], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "moving": [3], "flips12": 4, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [8.6, -2.6, 0.0, 0], "temp": [14.9, -15.1, 0.0, 0], "cond": [34400.0, -600.0, 0.41, 0], "ph": [8.2, -0.4, 0.0, 0], "turb": [86.55, 36.55, 0.99, 1]}}}]}
```

---
## Tình huống S29
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.268, "p_source": "model:logreg_hypoxia12h", "n_danger": 2, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "10010", "trigrams": [1, 1], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 4], "moving": [1], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [5.95, 0.05, 0.54, 1], "temp": [26.7, -3.3, 0.01, 0], "cond": [18000.0, -17000.0, 0.0, 0], "ph": [7.6, 0.2, 0.98, 1], "turb": [20.2, -29.8, 0.03, 0]}}}]}
```

---
## Tình huống S07
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, 2], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [7.7, -1.7, 0.01, 0], "temp": [18.35, -11.65, 0.0, 0], "cond": [16000.0, -19000.0, 0.0, 0], "ph": [8.0, -0.2, 0.02, 0], "turb": [149.0, 99.0, 1.0, 1]}}}]}
```

---
## Tình huống S02
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.108, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [6.3, -0.3, 0.29, 0], "temp": [28.1, -1.9, 0.05, 0], "cond": [28000.0, -7000.0, 0.01, 0], "ph": [8.0, -0.2, 0.02, 0], "turb": [41.65, -8.35, 0.27, 0]}}}]}
```

---
## Tình huống S14
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "n_danger": 1, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, 2], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [9.85, -3.85, 0.0, 0], "temp": [10.55, -19.45, 0.0, 0], "cond": [10400.0, -24600.0, 0.0, 0], "ph": [8.0, -0.2, 0.02, 0], "turb": [129.0, 79.0, 1.0, 1]}}}]}
```

---
## Tình huống S03
```json
{"icsp": "0.5.1", "registry": "usgs_estuary@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "n_danger": 0, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, 0], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [], "moving": [], "flips12": 1, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"do": [8.75, -2.75, 0.0, 0], "temp": [21.4, -8.6, 0.0, 0], "cond": [31300.0, -3700.0, 0.1, 0], "ph": [7.9, -0.1, 0.12, 0], "turb": [42.5, -7.5, 0.29, 0]}}}]}
```