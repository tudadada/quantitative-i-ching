# Bộ đề H6 — bạn là Agent B (kỹ sư vận hành trạm bơm)
Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái 8 cảm biến của một máy bơm công nghiệp tại thời điểm T.
Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.
Cuối cùng trả về MỘT mảng JSON, mỗi phần tử: {"case":"Sxx","A1":"có","A2":"...","A3":"...","A4":"...","A5":"cơ–thủy lực|điện–nhiệt|bằng nhau","C1":35,"D1":1}

Thông điệp theo chuẩn ICSP v0.5 (kế thừa v0.3). Đặc tả chuẩn:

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


Registry skab_pump@1 — Bơm nước công nghiệp SKAB (8 cảm biến, z so với 100 điểm đầu):
  Mạng mech (Cơ – thủy lực), 4 tầng, thứ tự = ưu tiên:
    tầng 1 · acc1 = Rung 1 (Accelerometer1RMS) (z); state=1 khi |x| > 2
    tầng 2 · acc2 = Rung 2 (Accelerometer2RMS) (z); state=1 khi |x| > 2
    tầng 3 · pressure = Áp suất (Pressure) (z); state=1 khi |x| > 2
    tầng 4 · flow = Lưu lượng (Volume Flow RateRMS) (z); state=1 khi |x| > 2
  Mạng elec (Điện – nhiệt), 4 tầng, thứ tự = ưu tiên:
    tầng 1 · current = Dòng điện (Current) (z); state=1 khi |x| > 2
    tầng 2 · voltage = Điện áp (Voltage) (z); state=1 khi |x| > 2
    tầng 3 · temp = Nhiệt độ (Temperature) (z); state=1 khi |x| > 2
    tầng 4 · thermo = Cặp nhiệt (Thermocouple) (z); state=1 khi |x| > 2

Câu hỏi cho tình huống này (điểm đo mới nhất = T):
- A1: |z| của Rung 1 (Accelerometer1RMS) tại T có > 2 không? (có/không)
- A2: |z| của Áp suất (Pressure) tại T có > 2 không? (có/không)
- A3: |z| của Dòng điện (Current) tại T có > 2 không? (có/không)
- A4: |z| của Cặp nhiệt (Thermocouple) tại T có > 2 không? (có/không)
- A5: Nhóm nào có nhiều cảm biến |z| > 2 hơn tại T: "cơ–thủy lực" (rung 1, rung 2, áp suất, lưu lượng) hay "điện–nhiệt" (dòng, áp, nhiệt độ, cặp nhiệt) hay "bằng nhau"?
- C1: Xác suất (0–100) điểm T là bất thường?
- D1: Hành động: 0 = tiếp tục chạy, 1 = kiểm tra, 2 = dừng máy?

---
## Tình huống S25
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 5, "nets_danger": {"mech": 3, "elec": 2}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "1101", "trigrams": [3, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1, 2, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [172.62, 170.62, 1.0, 1], "acc2": [122.63, 120.63, 1.0, 1], "pressure": [-1.02, -0.98, 0.05, 0], "flow": [-5.29, 3.29, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.08, -1.92, 0.0, 0], "voltage": [0.17, -1.83, 0.0, 0], "temp": [-4.68, 2.68, 1.0, 1], "thermo": [-13.29, 11.29, 1.0, 1]}}}]}
```

---
## Tình huống S20
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.15, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.26, -1.74, 0.01, 0], "acc2": [-0.05, -1.95, 0.0, 0], "pressure": [-0.15, -1.85, 0.0, 0], "flow": [0.24, -1.76, 0.01, 0]}}}, {"id": "elec", "k": 4, "code": "0010", "trigrams": [4, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-1.27, -0.73, 0.1, 0], "voltage": [0.32, -1.68, 0.01, 0], "temp": [-17.55, 15.55, 1.0, 1], "thermo": [-0.9, -1.1, 0.04, 0]}}}]}
```

---
## Tình huống S04
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.12, "p_source": "model:logreg_fewshot", "n_danger": 0, "nets_danger": {"mech": 0, "elec": 0}, "worst_net": null}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.16, -1.84, 0.0, 0], "acc2": [0.43, -1.57, 0.01, 0], "pressure": [-0.2, -1.8, 0.0, 0], "flow": [-0.55, -1.45, 0.01, 0]}}}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 1, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.8, -1.2, 0.03, 0], "voltage": [-0.65, -1.35, 0.02, 0], "temp": [0.09, -1.91, 0.0, 0], "thermo": [-1.57, -0.43, 0.22, 0]}}}]}
```

---
## Tình huống S23
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [1], "flips12": 5, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-1.76, -0.24, 0.33, 0], "acc2": [-0.71, -1.29, 0.02, 0], "pressure": [0.54, -1.46, 0.01, 0], "flow": [3.1, 1.1, 0.96, 1]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [0.0, -2.0, 0.0, 0], "voltage": [-0.22, -1.78, 0.0, 0], "temp": [-1.62, -0.38, 0.24, 0], "thermo": [11.85, 9.85, 1.0, 1]}}}]}
```

---
## Tình huống S27
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.02, "p_source": "model:logreg_fewshot", "n_danger": 0, "nets_danger": {"mech": 0, "elec": 0}, "worst_net": null}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-1.24, -0.76, 0.09, 0], "acc2": [-0.06, -1.94, 0.0, 0], "pressure": [0.18, -1.82, 0.0, 0], "flow": [-0.06, -1.94, 0.0, 0]}}}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [0.47, -1.53, 0.01, 0], "voltage": [-0.12, -1.88, 0.0, 0], "temp": [0.82, -1.18, 0.03, 0], "thermo": [-0.03, -1.97, 0.0, 0]}}}]}
```

---
## Tình huống S31
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.94, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 1, "elec": 0}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.01, -1.99, 0.0, 0], "acc2": [0.66, -1.34, 0.02, 0], "pressure": [1.25, -0.75, 0.1, 0], "flow": [-4.23, 2.23, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.94, -1.06, 0.04, 0], "voltage": [-0.69, -1.31, 0.02, 0], "temp": [1.39, -0.61, 0.14, 0], "thermo": [-1.6, -0.4, 0.23, 0]}}}]}
```

---
## Tình huống S21
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.06, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [0.57, -1.43, 0.01, 0], "acc2": [0.54, -1.46, 0.01, 0], "pressure": [0.05, -1.95, 0.0, 0], "flow": [0.01, -1.99, 0.0, 0]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-1.25, -0.75, 0.1, 0], "voltage": [-0.33, -1.67, 0.01, 0], "temp": [0.77, -1.23, 0.02, 0], "thermo": [-3.7, 1.7, 0.99, 1]}}}]}
```

---
## Tình huống S39
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.99, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.57, -1.43, 0.01, 0], "acc2": [-1.58, -0.42, 0.22, 0], "pressure": [-1.17, -0.83, 0.08, 0], "flow": [-5.24, 3.24, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [3], "flips12": 6, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.15, -1.85, 0.0, 0], "voltage": [-0.37, -1.63, 0.01, 0], "temp": [1.92, -0.08, 0.44, 0], "thermo": [-14.78, 12.78, 1.0, 1]}}}]}
```

---
## Tình huống S14
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-1.25, -0.75, 0.09, 0], "acc2": [0.43, -1.57, 0.01, 0], "pressure": [-0.14, -1.86, 0.0, 0], "flow": [-6.77, 4.77, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [3], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [0.5, -1.5, 0.01, 0], "voltage": [0.24, -1.76, 0.01, 0], "temp": [1.82, -0.18, 0.37, 0], "thermo": [-2.56, 0.56, 0.84, 1]}}}]}
```

---
## Tình huống S09
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.04, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.32, -1.68, 0.01, 0], "acc2": [-0.15, -1.85, 0.0, 0], "pressure": [0.37, -1.63, 0.01, 0], "flow": [0.09, -1.91, 0.0, 0]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [3], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-1.69, -0.31, 0.28, 0], "voltage": [-0.99, -1.01, 0.05, 0], "temp": [-1.86, -0.14, 0.39, 0], "thermo": [-7.74, 5.74, 1.0, 1]}}}]}
```

---
## Tình huống S33
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.06, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 2, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.49, -1.51, 0.01, 0], "acc2": [-1.1, -0.9, 0.06, 0], "pressure": [0.83, -1.17, 0.03, 0], "flow": [0.15, -1.85, 0.0, 0]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.96, -1.04, 0.04, 0], "voltage": [-0.78, -1.22, 0.02, 0], "temp": [1.19, -0.81, 0.08, 0], "thermo": [-4.5, 2.5, 1.0, 1]}}}]}
```

---
## Tình huống S26
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.5, -1.5, 0.01, 0], "acc2": [-0.91, -1.09, 0.04, 0], "pressure": [0.26, -1.74, 0.01, 0], "flow": [-19.55, 17.55, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-1.04, -0.96, 0.05, 0], "voltage": [-0.8, -1.2, 0.03, 0], "temp": [1.36, -0.64, 0.13, 0], "thermo": [-2.48, 0.48, 0.81, 1]}}}]}
```

---
## Tình huống S15
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.82, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [0.63, -1.37, 0.02, 0], "acc2": [-0.73, -1.27, 0.02, 0], "pressure": [0.5, -1.5, 0.01, 0], "flow": [-3.56, 1.56, 0.99, 1]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.76, -1.24, 0.02, 0], "voltage": [1.39, -0.61, 0.14, 0], "temp": [1.34, -0.66, 0.12, 0], "thermo": [-2.44, 0.44, 0.79, 1]}}}]}
```

---
## Tình huống S40
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.13, -1.87, 0.0, 0], "acc2": [0.94, -1.06, 0.04, 0], "pressure": [1.05, -0.95, 0.05, 0], "flow": [-4.1, 2.1, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [0.14, -1.86, 0.0, 0], "voltage": [-0.33, -1.67, 0.01, 0], "temp": [-18.83, 16.83, 1.0, 1], "thermo": [-6.36, 4.36, 1.0, 1]}}}]}
```

---
## Tình huống S38
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.55, -1.45, 0.01, 0], "acc2": [-0.47, -1.53, 0.01, 0], "pressure": [0.01, -1.99, 0.0, 0], "flow": [-4.26, 2.26, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.89, -1.11, 0.03, 0], "voltage": [-0.82, -1.18, 0.03, 0], "temp": [-9.64, 7.64, 1.0, 1], "thermo": [-11.29, 9.29, 1.0, 1]}}}]}
```

---
## Tình huống S30
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.01, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 1, "elec": 0}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "1000", "trigrams": [1, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1], "moving": [], "flips12": 3, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [3.17, 1.17, 0.97, 1], "acc2": [1.02, -0.98, 0.05, 0], "pressure": [0.43, -1.57, 0.01, 0], "flow": [1.43, -0.57, 0.15, 0]}}}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 1, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [0.18, -1.82, 0.0, 0], "voltage": [0.03, -1.97, 0.0, 0], "temp": [0.57, -1.43, 0.01, 0], "thermo": [-0.13, -1.87, 0.0, 0]}}}]}
```

---
## Tình huống S17
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.88, "p_source": "model:logreg_fewshot", "n_danger": 4, "nets_danger": {"mech": 2, "elec": 2}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0101", "trigrams": [2, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [2, 4], "moving": [], "flips12": 5, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [0.69, -1.31, 0.02, 0], "acc2": [2.43, 0.43, 0.79, 1], "pressure": [0.23, -1.77, 0.0, 0], "flow": [-3.0, 1.0, 0.95, 1]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [0.75, -1.25, 0.02, 0], "voltage": [0.37, -1.63, 0.01, 0], "temp": [-14.8, 12.8, 1.0, 1], "thermo": [-4.5, 2.5, 1.0, 1]}}}]}
```

---
## Tình huống S29
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.84, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 1, "elec": 0}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.12, -1.88, 0.0, 0], "acc2": [0.34, -1.66, 0.01, 0], "pressure": [-1.64, -0.36, 0.25, 0], "flow": [-3.78, 1.78, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [3], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [0.76, -1.24, 0.02, 0], "voltage": [-0.31, -1.69, 0.01, 0], "temp": [1.81, -0.19, 0.36, 0], "thermo": [-1.34, -0.66, 0.12, 0]}}}]}
```

---
## Tình huống S34
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [0.4, -1.6, 0.01, 0], "acc2": [-0.11, -1.89, 0.0, 0], "pressure": [1.33, -0.67, 0.12, 0], "flow": [-9.9, 7.9, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 1, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.5, -1.5, 0.01, 0], "voltage": [0.21, -1.79, 0.0, 0], "temp": [8.54, 6.54, 1.0, 1], "thermo": [-2.8, 0.8, 0.92, 1]}}}]}
```

---
## Tình huống S03
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.8, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [0.03, -1.97, 0.0, 0], "acc2": [0.98, -1.02, 0.04, 0], "pressure": [0.22, -1.78, 0.0, 0], "flow": [-1.4, -0.6, 0.14, 0]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [1.05, -0.95, 0.05, 0], "voltage": [0.48, -1.52, 0.01, 0], "temp": [1.23, -0.77, 0.09, 0], "thermo": [-3.3, 1.3, 0.98, 1]}}}]}
```

---
## Tình huống S24
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.13, "p_source": "model:logreg_fewshot", "n_danger": 0, "nets_danger": {"mech": 0, "elec": 0}, "worst_net": null}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 3, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [0.12, -1.88, 0.0, 0], "acc2": [0.75, -1.25, 0.02, 0], "pressure": [0.03, -1.97, 0.0, 0], "flow": [-0.47, -1.53, 0.01, 0]}}}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.08, -1.92, 0.0, 0], "voltage": [0.74, -1.26, 0.02, 0], "temp": [-1.09, -0.91, 0.06, 0], "thermo": [1.41, -0.59, 0.15, 0]}}}]}
```

---
## Tình huống S10
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.32, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [0.86, -1.14, 0.03, 0], "acc2": [1.2, -0.8, 0.08, 0], "pressure": [0.11, -1.89, 0.0, 0], "flow": [0.24, -1.76, 0.01, 0]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-1.24, -0.76, 0.09, 0], "voltage": [0.11, -1.89, 0.0, 0], "temp": [0.99, -1.01, 0.05, 0], "thermo": [-2.47, 0.47, 0.8, 1]}}}]}
```

---
## Tình huống S37
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [4], "flips12": 3, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [0.16, -1.84, 0.0, 0], "acc2": [1.25, -0.75, 0.1, 0], "pressure": [-0.22, -1.78, 0.0, 0], "flow": [2.23, 0.23, 0.66, 1]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [3], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.89, -1.11, 0.03, 0], "voltage": [-0.67, -1.33, 0.02, 0], "temp": [-1.77, -0.23, 0.33, 0], "thermo": [-4.16, 2.16, 1.0, 1]}}}]}
```

---
## Tình huống S07
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.9, "p_source": "model:logreg_fewshot", "n_danger": 0, "nets_danger": {"mech": 0, "elec": 0}, "worst_net": null}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.33, -1.67, 0.01, 0], "acc2": [0.88, -1.12, 0.03, 0], "pressure": [-1.03, -0.97, 0.05, 0], "flow": [-1.41, -0.59, 0.14, 0]}}}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [0.88, -1.12, 0.03, 0], "voltage": [0.47, -1.53, 0.01, 0], "temp": [-0.39, -1.61, 0.01, 0], "thermo": [-0.59, -1.41, 0.01, 0]}}}]}
```

---
## Tình huống S22
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.13, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 0, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.87, -1.13, 0.03, 0], "acc2": [0.6, -1.4, 0.01, 0], "pressure": [-0.37, -1.63, 0.01, 0], "flow": [0.22, -1.78, 0.0, 0]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-1.04, -0.96, 0.05, 0], "voltage": [-0.96, -1.04, 0.04, 0], "temp": [-8.97, 6.97, 1.0, 1], "thermo": [-11.88, 9.88, 1.0, 1]}}}]}
```

---
## Tình huống S11
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.1, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.05, -1.95, 0.0, 0], "acc2": [0.01, -1.99, 0.0, 0], "pressure": [-0.74, -1.26, 0.02, 0], "flow": [-0.42, -1.58, 0.01, 0]}}}, {"id": "elec", "k": 4, "code": "0010", "trigrams": [4, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [1.36, -0.64, 0.13, 0], "voltage": [0.12, -1.88, 0.0, 0], "temp": [-7.69, 5.69, 1.0, 1], "thermo": [-1.4, -0.6, 0.14, 0]}}}]}
```

---
## Tình huống S18
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-1.05, -0.95, 0.05, 0], "acc2": [-1.1, -0.9, 0.06, 0], "pressure": [-0.83, -1.17, 0.03, 0], "flow": [-4.9, 2.9, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [0.01, -1.99, 0.0, 0], "voltage": [-0.27, -1.73, 0.01, 0], "temp": [7.25, 5.25, 1.0, 1], "thermo": [-3.89, 1.89, 1.0, 1]}}}]}
```

---
## Tình huống S02
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.09, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.18, -1.82, 0.0, 0], "acc2": [-1.4, -0.6, 0.14, 0], "pressure": [0.28, -1.72, 0.01, 0], "flow": [1.03, -0.97, 0.05, 0]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 1, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.17, -1.83, 0.0, 0], "voltage": [0.21, -1.79, 0.0, 0], "temp": [0.69, -1.31, 0.02, 0], "thermo": [-6.59, 4.59, 1.0, 1]}}}]}
```

---
## Tình huống S01
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.06, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 0, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.52, -1.48, 0.01, 0], "acc2": [0.17, -1.83, 0.0, 0], "pressure": [0.34, -1.66, 0.01, 0], "flow": [0.16, -1.84, 0.0, 0]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [1.42, -0.58, 0.15, 0], "voltage": [0.72, -1.28, 0.02, 0], "temp": [-7.52, 5.52, 1.0, 1], "thermo": [-2.84, 0.84, 0.92, 1]}}}]}
```

---
## Tình huống S06
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 3, "elec": 0}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "1101", "trigrams": [3, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1, 2, 4], "moving": [1], "flips12": 12, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-2.14, 0.14, 0.61, 1], "acc2": [-3.01, 1.01, 0.95, 1], "pressure": [0.22, -1.78, 0.0, 0], "flow": [2.48, 0.48, 0.81, 1]}}}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [4], "flips12": 3, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.2, -1.8, 0.0, 0], "voltage": [-0.72, -1.28, 0.02, 0], "temp": [-0.66, -1.34, 0.02, 0], "thermo": [1.76, -0.24, 0.33, 0]}}}]}
```

---
## Tình huống S13
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.3, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "1000", "trigrams": [1, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-4.71, 2.71, 1.0, 1], "acc2": [-1.19, -0.81, 0.08, 0], "pressure": [0.51, -1.49, 0.01, 0], "flow": [-1.18, -0.82, 0.08, 0]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.76, -1.24, 0.02, 0], "voltage": [-0.16, -1.84, 0.0, 0], "temp": [2.32, 0.32, 0.73, 1], "thermo": [-4.23, 2.23, 1.0, 1]}}}]}
```

---
## Tình huống S12
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.03, "p_source": "model:logreg_fewshot", "n_danger": 0, "nets_danger": {"mech": 0, "elec": 0}, "worst_net": null}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [0.84, -1.16, 0.03, 0], "acc2": [0.26, -1.74, 0.01, 0], "pressure": [0.15, -1.85, 0.0, 0], "flow": [-0.06, -1.94, 0.0, 0]}}}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.4, -1.6, 0.01, 0], "voltage": [1.08, -0.92, 0.06, 0], "temp": [0.78, -1.22, 0.02, 0], "thermo": [-1.51, -0.49, 0.19, 0]}}}]}
```

---
## Tình huống S19
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 2, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "1001", "trigrams": [1, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1, 4], "moving": [2], "flips12": 7, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-3.84, 1.84, 1.0, 1], "acc2": [-1.74, -0.26, 0.31, 0], "pressure": [-0.3, -1.7, 0.01, 0], "flow": [5.57, 3.57, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [3], "flips12": 4, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.18, -1.82, 0.0, 0], "voltage": [0.28, -1.72, 0.01, 0], "temp": [1.96, -0.04, 0.47, 0], "thermo": [-7.33, 5.33, 1.0, 1]}}}]}
```

---
## Tình huống S32
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.01, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 0, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [1.36, -0.64, 0.13, 0], "acc2": [0.35, -1.65, 0.01, 0], "pressure": [-0.7, -1.3, 0.02, 0], "flow": [1.12, -0.88, 0.07, 0]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-1.05, -0.95, 0.06, 0], "voltage": [-0.86, -1.14, 0.03, 0], "temp": [3.61, 1.61, 0.99, 1], "thermo": [-4.95, 2.95, 1.0, 1]}}}]}
```

---
## Tình huống S05
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.17, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [2], "flips12": 6, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-1.23, -0.77, 0.09, 0], "acc2": [-1.73, -0.27, 0.31, 0], "pressure": [-0.5, -1.5, 0.01, 0], "flow": [-1.11, -0.89, 0.06, 0]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-1.3, -0.7, 0.11, 0], "voltage": [-1.38, -0.62, 0.13, 0], "temp": [-0.33, -1.67, 0.01, 0], "thermo": [-4.9, 2.9, 1.0, 1]}}}]}
```

---
## Tình huống S28
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.98, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 2, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "1100", "trigrams": [3, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1, 2], "moving": [4], "flips12": 3, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [244.43, 242.43, 1.0, 1], "acc2": [205.86, 203.86, 1.0, 1], "pressure": [-0.34, -1.66, 0.01, 0], "flow": [-1.78, -0.22, 0.34, 0]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [0.73, -1.27, 0.02, 0], "voltage": [0.34, -1.66, 0.01, 0], "temp": [-1.3, -0.7, 0.11, 0], "thermo": [2.54, 0.54, 0.83, 1]}}}]}
```

---
## Tình huống S16
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [0.35, -1.65, 0.01, 0], "acc2": [0.83, -1.17, 0.03, 0], "pressure": [0.36, -1.64, 0.01, 0], "flow": [-8.96, 6.96, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [1, 3], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-1.86, -0.14, 0.4, 0], "voltage": [-1.27, -0.73, 0.1, 0], "temp": [1.82, -0.18, 0.37, 0], "thermo": [-5.81, 3.81, 1.0, 1]}}}]}
```

---
## Tình huống S36
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.73, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [4], "flips12": 5, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.11, -1.89, 0.0, 0], "acc2": [0.67, -1.33, 0.02, 0], "pressure": [-0.0, -2.0, 0.0, 0], "flow": [-2.19, 0.19, 0.64, 1]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.22, -1.78, 0.0, 0], "voltage": [1.03, -0.97, 0.05, 0], "temp": [-4.53, 2.53, 1.0, 1], "thermo": [-4.17, 2.17, 1.0, 1]}}}]}
```

---
## Tình huống S35
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.71, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 0, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-1.03, -0.97, 0.05, 0], "acc2": [-1.33, -0.67, 0.12, 0], "pressure": [-0.58, -1.42, 0.01, 0], "flow": [-0.42, -1.58, 0.01, 0]}}}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.54, -1.46, 0.01, 0], "voltage": [-0.09, -1.91, 0.0, 0], "temp": [-9.96, 7.96, 1.0, 1], "thermo": [-15.84, 13.84, 1.0, 1]}}}]}
```

---
## Tình huống S08
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.96, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [2], "flips12": 0, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"acc1": [-0.42, -1.58, 0.01, 0], "acc2": [-1.75, -0.25, 0.32, 0], "pressure": [-0.0, -2.0, 0.0, 0], "flow": [-4.65, 2.65, 1.0, 1]}}}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 5, "body": {"fields": ["value", "margin", "mu", "state"], "axes": {"current": [-0.2, -1.8, 0.0, 0], "voltage": [0.13, -1.87, 0.0, 0], "temp": [1.68, -0.32, 0.28, 0], "thermo": [-15.42, 13.42, 1.0, 1]}}}]}
```