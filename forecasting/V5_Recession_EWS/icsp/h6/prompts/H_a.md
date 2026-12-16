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

Lưu ý: trong bộ đề này các mạng KHÔNG có khối `body` (được phép lược bớt).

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
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 5, "nets_danger": {"mech": 3, "elec": 2}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "1101", "trigrams": [3, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1, 2, 4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S29
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.84, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 1, "elec": 0}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [3], "flips12": 0}]}
```

---
## Tình huống S36
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.73, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [4], "flips12": 5}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S30
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.01, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 1, "elec": 0}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "1000", "trigrams": [1, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1], "moving": [], "flips12": 3}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 1}]}
```

---
## Tình huống S39
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.99, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [3], "flips12": 6}]}
```

---
## Tình huống S20
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.15, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0010", "trigrams": [4, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3], "moving": [], "flips12": 0}]}
```

---
## Tình huống S12
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.03, "p_source": "model:logreg_fewshot", "n_danger": 0, "nets_danger": {"mech": 0, "elec": 0}, "worst_net": null}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 0}]}
```

---
## Tình huống S06
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 3, "elec": 0}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "1101", "trigrams": [3, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1, 2, 4], "moving": [1], "flips12": 12}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [4], "flips12": 3}]}
```

---
## Tình huống S13
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.3, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "1000", "trigrams": [1, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S34
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 1}]}
```

---
## Tình huống S27
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.02, "p_source": "model:logreg_fewshot", "n_danger": 0, "nets_danger": {"mech": 0, "elec": 0}, "worst_net": null}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 0}]}
```

---
## Tình huống S26
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S24
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.13, "p_source": "model:logreg_fewshot", "n_danger": 0, "nets_danger": {"mech": 0, "elec": 0}, "worst_net": null}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 3}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 0}]}
```

---
## Tình huống S21
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.06, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S35
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.71, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 0, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S19
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 2, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "1001", "trigrams": [1, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1, 4], "moving": [2], "flips12": 7}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [3], "flips12": 4}]}
```

---
## Tình huống S08
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.96, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [2], "flips12": 0}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 5}]}
```

---
## Tình huống S28
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.98, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 2, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "1100", "trigrams": [3, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [1, 2], "moving": [4], "flips12": 3}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S10
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.32, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S32
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.01, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 0, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S05
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.17, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [2], "flips12": 6}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S01
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.06, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 0, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S23
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [1], "flips12": 5}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S40
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S16
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [1, 3], "flips12": 0}]}
```

---
## Tình huống S18
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S17
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.88, "p_source": "model:logreg_fewshot", "n_danger": 4, "nets_danger": {"mech": 2, "elec": 2}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0101", "trigrams": [2, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [2, 4], "moving": [], "flips12": 5}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S09
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.04, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [3], "flips12": 0}]}
```

---
## Tình huống S11
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.1, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0010", "trigrams": [4, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3], "moving": [], "flips12": 0}]}
```

---
## Tình huống S02
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.09, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 1}]}
```

---
## Tình huống S03
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.8, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S22
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.13, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 0, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S04
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.12, "p_source": "model:logreg_fewshot", "n_danger": 0, "nets_danger": {"mech": 0, "elec": 0}, "worst_net": null}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 1}]}
```

---
## Tình huống S37
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [4], "flips12": 3}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [3], "flips12": 0}]}
```

---
## Tình huống S15
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.82, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S33
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.06, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 0, "elec": 1}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 2}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [], "flips12": 0}]}
```

---
## Tình huống S14
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 2, "nets_danger": {"mech": 1, "elec": 1}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 2}, {"id": "elec", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [4], "moving": [3], "flips12": 0}]}
```

---
## Tình huống S31
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.94, "p_source": "model:logreg_fewshot", "n_danger": 1, "nets_danger": {"mech": 1, "elec": 0}, "worst_net": "mech"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 0}]}
```

---
## Tình huống S07
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 0.9, "p_source": "model:logreg_fewshot", "n_danger": 0, "nets_danger": {"mech": 0, "elec": 0}, "worst_net": null}, "nets": [{"id": "mech", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0000", "trigrams": [0, 0], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [], "moving": [], "flips12": 0}]}
```

---
## Tình huống S38
```json
{"icsp": "0.5", "registry": "skab_pump@1", "as_of": "T", "decision": {"p_event": 1.0, "p_source": "model:logreg_fewshot", "n_danger": 3, "nets_danger": {"mech": 1, "elec": 2}, "worst_net": "elec"}, "nets": [{"id": "mech", "k": 4, "code": "0001", "trigrams": [0, 1], "upper_bits": 1, "axes": ["acc1", "acc2", "pressure", "flow"], "danger": [4], "moving": [], "flips12": 0}, {"id": "elec", "k": 4, "code": "0011", "trigrams": [4, 1], "upper_bits": 1, "axes": ["current", "voltage", "temp", "thermo"], "danger": [3, 4], "moving": [], "flips12": 0}]}
```