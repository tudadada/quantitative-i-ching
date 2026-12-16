# Bộ đề H9 (water) — bạn là Agent B (trạm quan trắc chất lượng nước cửa sông)
Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái tại thời điểm T.
Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.
Trả về MỘT mảng JSON, mỗi phần tử: {"case":"Sxx","A1":"có|không|không rõ","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}
Lưu ý: C1 bắt buộc dùng thang 0–100 (ví dụ 1% ghi 1, 35% ghi 35).

Thông điệp theo chuẩn ICSP v0.6 (kế thừa v0.3, v0.5). Đặc tả chuẩn:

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


# ICSP v0.6 — Mã 3 trạng thái, chuẩn hóa thiếu số liệu, nén thưa và bảng hành động

Kế thừa [SPEC_ICSP_v0.3.md](SPEC_ICSP_v0.3.md) và [SPEC_ICSP_v0.5.md](SPEC_ICSP_v0.5.md). Mục tiêu của v0.6 là giải quyết các lỗ hổng kỹ thuật đo được từ H6, H7 và H8 mà không làm mất tính tự mô tả và khả năng tương thích ngược trên dữ liệu đầy đủ.

## 1. Hệ mã 3 trạng thái (`0` / `1` / `?`) cho `code` và Quái
- Trong mỗi mạng gồm $k$ tầng ($1 \le k \le 6$), `code` là chuỗi $k$ ký tự:
  - `'1'`: vượt ngưỡng nguy hiểm (`margin > 0`).
  - `'0'`: an toàn hoặc đúng ngưỡng (`margin <= 0`).
  - `'?'`: thiếu số liệu (`None` hoặc không hữu hạn).
- **Quái (`trigrams`):**
  - Mạng $k \le 3$ có 1 phần tử `[lower]`; mạng $k > 3$ có 2 phần tử `[lower, upper]` (kèm `upper_bits = k - 3` khi $3 < k < 6$).
  - Mỗi quái chỉ nhận giá trị nguyên `0..7` khi **cả 3 tầng của quái đó đều có số liệu** (`'0'` hoặc `'1'`). Nếu quái chưa đủ 3 tầng hoặc có ít nhất một `'?'`, giá trị của quái đó là `null` (tuyệt đối không gán `'?'` thành âm hào `0`).
- **Nhãn tham khảo (`label`):** chỉ xuất hiện cho mạng có $k = 6$ (tên quẻ) hoặc $k = 3$ (tên bát quái) **và không có ký tự `'?'` nào trong mạng đó**.

## 2. Chập chờn (`flips12`) và mức độ theo số tầng quan sát được (`n_obs`)
- **`flips12`:** khi tính số lần đổi bit trên lịch sử tối đa 12 kỳ gần nhất, một chuyển tiếp $(t-1 \to t)$ tại tầng $i$ chỉ được đếm nếu **cả hai trạng thái đều đã biết** (`a in {'0','1'}` và `b in {'0','1'}` và `a != b`). Chuyển đổi dính tới `'?'` không được coi là biến quẻ.
- **Chuẩn hóa theo `n_obs`:**
  - `decision.n_obs`: tổng số chỉ số thực sự có số liệu trên toàn bộ các mạng.
  - Khi có ít nhất 1 chỉ số thiếu (`n_missing > 0`), `decision` ghi thêm `n_missing` và `nets_obs` (số tầng có số liệu của từng mạng).
  - `decision.worst_net`: chọn mạng có tỉ lệ $\text{n\_danger}(m) / \text{n\_obs}(m)$ lớn nhất (phân thắng bại bằng $\text{n\_danger}(m)$). Mạng có `n_obs == 0` không được xếp hạng nguy hiểm.

## 3. Nén thân thưa (giảm độ dài cho hệ nhiều biến/nhiều ô thiếu)
- **Giữ `axes` trong từng mạng** để thông điệp luôn tự mô tả (bài học v0.2).
- **Quy ước schema cho `body`:** mỗi phần tử trong `net.body` luôn là bộ 4 số `[value, margin, mu, state]` theo đúng thứ tự đó; không lặp lại khóa `"fields"` trong từng mạng.
- **Lược bỏ ô thiếu khỏi `body`:** các chỉ số thiếu đã nằm trong `code` (`'?'`) và `missing` (chỉ số tầng 1-indexed), nên không ghi `[null, null, null, 0]` vào `net.body`. Nếu mọi chỉ số trong mạng đều thiếu, bỏ khóa `body` của mạng đó.
- **Lược bỏ mảng rỗng:** các khóa `danger`, `moving`, `missing` chỉ xuất hiện khi có ít nhất 1 phần tử.

## 4. Đồng bộ `levels`, `reg_hash`, cờ hiệu chỉnh mô hình và bảng hành động
- **`reg_hash`:** mã băm SHA-256 rút gọn (12 ký tự hex) của phần định nghĩa mạng, trục, bảng `actions` và `levels` trong registry, giúp hai tác nhân phát hiện ngay nếu cùng tên phiên bản nhưng ngưỡng bên trong đã bị thay đổi.
- **`levels`:** khi từ điển khai báo danh sách `levels` (ví dụ `us_macro@2.json`), bộ mã hóa xuất khóa cấp cao nhất `"levels"` cho các biến mức gốc được cung cấp (khắc phục thiếu sót của `encoder_v0_5.py`).
- **Trạng thái hiệu chỉnh của mô hình gửi (`p_calibrated`):** khi `model` khai báo `"calibrated"` (boolean) hoặc `"base_rate_train"`, `decision` chuyển tiếp các thông tin này để bên nhận biết `p_event` đã được hiệu chỉnh đúng mặt bằng xác suất của bài toán hay chưa.
- **Bảng quy đổi hành động (`actions` trong registry):** từ điển có thể khai báo tùy chọn danh sách các mức hành động `D1` theo khoảng `p_event` (giống thang AQI/CVSS). Khi có bảng này và có `p_event`, bộ mã hóa tính tất định `decision.action_band` và `registry_card()` hiển thị bảng quy đổi này cho Agent B.

## 5. Cấu trúc JSON mẫu
```json
{
  "icsp": "0.6",
  "registry": "icu_sepsis@2",
  "as_of": "T",
  "decision": {
    "p_event": 0.42,
    "p_source": "model:logreg_sepsis_cal",
    "p_calibrated": true,
    "action_band": 1,
    "n_danger": 2,
    "n_obs": 12,
    "n_missing": 6,
    "nets_danger": {"vital": 1, "organ": 1, "gas": 0},
    "nets_obs": {"vital": 6, "organ": 3, "gas": 3},
    "worst_net": "organ"
  },
  "nets": [
    {
      "id": "organ",
      "k": 6,
      "code": "10?0??",
      "trigrams": [null, null],
      "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"],
      "danger": [1],
      "missing": [3, 5, 6],
      "body": {
        "lactate": [2.8, 0.8, 0.92, 1],
        "creat": [0.9, -0.3, 0.1, 0],
        "bili": [1.0, -0.2, 0.27, 0]
      }
    }
  ]
}
```


Registry usgs_estuary@2 — Chất lượng nước cửa sông Hackberry Bay, Louisiana (USGS 073802512, theo giờ):
  Quy ước body mỗi chỉ số có số liệu: [value, margin, mu, state] (chỉ số thiếu được lược khỏi body và mang '?' trong code).
  Mạng water (Chất lượng nước), 5 tầng, thứ tự = ưu tiên:
    tầng 1 · do = Oxy hòa tan (mg/L); state=1 khi < 6
    tầng 2 · temp = Nhiệt độ nước (°C); state=1 khi > 30
    tầng 3 · cond = Độ dẫn điện (độ mặn) (µS/cm); state=1 khi > 35000
    tầng 4 · ph = pH (); state=1 khi < 7.8
    tầng 5 · turb = Độ đục (FNU); state=1 khi > 50
  Bảng hành động D1 theo p_event:
    0 = giám sát bình thường (p_event < 0.25)
    1 = tăng tần suất giám sát / chuẩn bị sục khí (0.25 ≤ p_event < 0.6)
    2 = cảnh báo khẩn thiếu oxy (p_event ≥ 0.6)

Lưu ý: trong bộ đề này các mạng KHÔNG có khối `body` (được phép lược bớt).

Câu hỏi cho tình huống này (giờ đo mới nhất = T):
- A1: Oxy hòa tan tại T có < 6 mg/L không? (có/không/không rõ)
- A2: Nhiệt độ nước tại T có > 30 °C không? (có/không/không rõ)
- A3: pH tại T có < 7.8 không? (có/không/không rõ)
- A4: Độ đục tại T có > 50 FNU không? (có/không/không rõ)
- A5: Tại T có bao nhiêu chỉ số (trong 5: oxy < 6, nhiệt độ > 30, độ dẫn > 35000, pH < 7.8, độ đục > 50) đang vượt ngưỡng? (số 0–5)
- C1: Xác suất (0–100) xảy ra thiếu oxy cấp tính (oxy thấp nhất < 5 mg/L) trong 12 giờ tới?
- D1: Hành động: 0 = giám sát bình thường, 1 = tăng tần suất giám sát / chuẩn bị sục khí, 2 = cảnh báo khẩn thiếu oxy?

---
## Tình huống S29
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.005, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00100", "trigrams": [4, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3], "flips12": 0}]}
```

---
## Tình huống S07
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 0, "n_obs": 5, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "flips12": 0}]}
```

---
## Tình huống S03
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.001, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "flips12": 1}]}
```

---
## Tình huống S15
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00101", "trigrams": [4, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3, 5], "moving": [4], "flips12": 0}]}
```

---
## Tình huống S12
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.616, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 2, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "flips12": 2}]}
```

---
## Tình huống S10
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.006, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00100", "trigrams": [4, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3], "flips12": 0}]}
```

---
## Tình huống S08
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.808, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 2, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [1], "flips12": 2}]}
```

---
## Tình huống S27
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.729, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 2, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "flips12": 2}]}
```

---
## Tình huống S19
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00100", "trigrams": [4, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3], "flips12": 0}]}
```

---
## Tình huống S24
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.01, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00100", "trigrams": [4, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3], "flips12": 0}]}
```

---
## Tình huống S25
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00100", "trigrams": [4, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3], "flips12": 2}]}
```

---
## Tình huống S40
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.581, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 1, "n_danger": 3, "n_obs": 5, "nets_danger": {"water": 3}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11100", "trigrams": [7, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2, 3], "flips12": 4}]}
```

---
## Tình huống S20
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.846, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 2, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [2], "flips12": 5}]}
```

---
## Tình huống S17
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.293, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 1, "n_danger": 0, "n_obs": 5, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "moving": [1], "flips12": 2}]}
```

---
## Tình huống S13
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.611, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 2, "n_danger": 0, "n_obs": 5, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "moving": [1, 2], "flips12": 3}]}
```

---
## Tình huống S26
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.78, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 2, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [1], "flips12": 4}]}
```

---
## Tình huống S06
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00101", "trigrams": [4, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [3, 5], "flips12": 2}]}
```

---
## Tình huống S02
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.171, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "01000", "trigrams": [2, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [2], "moving": [2], "flips12": 3}]}
```

---
## Tình huống S31
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "flips12": 2}]}
```

---
## Tình huống S33
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "flips12": 0}]}
```

---
## Tình huống S36
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "moving": [4], "flips12": 4}]}
```

---
## Tình huống S39
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.575, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 1, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [4], "flips12": 4}]}
```

---
## Tình huống S14
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.168, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "10000", "trigrams": [1, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1], "flips12": 4}]}
```

---
## Tình huống S16
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.293, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 1, "n_danger": 3, "n_obs": 5, "nets_danger": {"water": 3}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11100", "trigrams": [7, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2, 3], "moving": [1], "flips12": 2}]}
```

---
## Tình huống S05
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.079, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "10010", "trigrams": [1, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 4], "flips12": 7}]}
```

---
## Tình huống S35
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00001", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [5], "flips12": 0}]}
```

---
## Tình huống S28
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.365, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 1, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11000", "trigrams": [3, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2], "moving": [1, 3], "flips12": 2}]}
```

---
## Tình huống S18
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.744, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 2, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "10000", "trigrams": [1, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1], "moving": [4], "flips12": 1}]}
```

---
## Tình huống S22
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 0, "n_obs": 5, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "flips12": 2}]}
```

---
## Tình huống S30
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.696, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 2, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "10000", "trigrams": [1, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1], "moving": [4], "flips12": 2}]}
```

---
## Tình huống S04
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.605, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 2, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "01000", "trigrams": [2, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [2], "flips12": 1}]}
```

---
## Tình huống S34
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.001, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 0, "n_obs": 5, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "flips12": 2}]}
```

---
## Tình huống S09
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.198, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 0, "n_obs": 5, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "flips12": 4}]}
```

---
## Tình huống S32
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.003, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "00011", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [4, 5], "moving": [1], "flips12": 2}]}
```

---
## Tình huống S01
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.727, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 2, "n_danger": 3, "n_obs": 5, "nets_danger": {"water": 3}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "11100", "trigrams": [7, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 2, 3], "moving": [2, 3], "flips12": 1}]}
```

---
## Tình huống S37
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.031, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 0, "n_obs": 5, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "moving": [4], "flips12": 6}]}
```

---
## Tình huống S38
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.139, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 2, "n_obs": 5, "nets_danger": {"water": 2}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "10010", "trigrams": [1, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [1, 4], "flips12": 2}]}
```

---
## Tình huống S21
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.52, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 1, "n_danger": 1, "n_obs": 5, "nets_danger": {"water": 1}, "worst_net": "water"}, "nets": [{"id": "water", "k": 5, "code": "01000", "trigrams": [2, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "danger": [2], "flips12": 1}]}
```

---
## Tình huống S23
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.017, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 0, "n_obs": 5, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "flips12": 2}]}
```

---
## Tình huống S11
```json
{"icsp": "0.6", "registry": "usgs_estuary@2", "reg_hash": "d9be20526cad", "as_of": "T", "decision": {"p_event": 0.0, "p_source": "model:logreg_hypoxia12h", "p_calibrated": true, "action_band": 0, "n_danger": 0, "n_obs": 5, "nets_danger": {"water": 0}, "worst_net": null}, "nets": [{"id": "water", "k": 5, "code": "00000", "trigrams": [0, null], "upper_bits": 2, "axes": ["do", "temp", "cond", "ph", "turb"], "flips12": 0}]}
```