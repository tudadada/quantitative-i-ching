# Bộ đề H9 (sepsis) — bạn là Agent B (bác sĩ hồi sức tích cực)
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


Registry icu_sepsis@2 — Bệnh nhân hồi sức (PhysioNet 2019, theo giờ, giá trị gần nhất đã đo):
  Quy ước body mỗi chỉ số có số liệu: [value, margin, mu, state] (chỉ số thiếu được lược khỏi body và mang '?' trong code).
  Mạng vital (Sinh hiệu), 6 tầng, thứ tự = ưu tiên:
    tầng 1 · map = Huyết áp trung bình MAP (mmHg); state=1 khi < 65
    tầng 2 · sbp = Huyết áp tâm thu (mmHg); state=1 khi < 100
    tầng 3 · resp = Nhịp thở (lần/phút); state=1 khi > 22
    tầng 4 · hr = Nhịp tim (lần/phút); state=1 khi > 90
    tầng 5 · temp_dev = Độ lệch thân nhiệt so với 37 (°C); state=1 khi |x| > 1
    tầng 6 · o2sat = SpO2 (%); state=1 khi < 92
  Mạng organ (Xét nghiệm tạng), 6 tầng, thứ tự = ưu tiên:
    tầng 1 · lactate = Lactate (mmol/L); state=1 khi > 2
    tầng 2 · creat = Creatinine (mg/dL); state=1 khi > 1.2
    tầng 3 · plt = Tiểu cầu (nghìn/µL); state=1 khi < 150
    tầng 4 · bili = Bilirubin toàn phần (mg/dL); state=1 khi > 1.2
    tầng 5 · wbc_dev = Độ lệch bạch cầu so với 8 (nghìn/µL); state=1 khi |x| > 4
    tầng 6 · glucose = Đường huyết (mg/dL); state=1 khi > 140
  Mạng gas (Khí máu – điện giải), 6 tầng, thứ tự = ưu tiên:
    tầng 1 · ph = pH máu (); state=1 khi < 7.35
    tầng 2 · hco3 = Bicarbonate HCO3 (mmol/L); state=1 khi < 22
    tầng 3 · be = Kiềm dư (Base excess) (mmol/L); state=1 khi < -2
    tầng 4 · paco2 = PaCO2 (mmHg); state=1 khi < 32
    tầng 5 · fio2 = Tỉ lệ oxy thở vào FiO2 (); state=1 khi > 0.4
    tầng 6 · bun = Ure máu BUN (mg/dL); state=1 khi > 20
  Bảng hành động D1 theo p_event:
    0 = theo dõi thường quy (p_event < 0.25)
    1 = đánh giá sepsis / làm thêm xét nghiệm (0.25 ≤ p_event < 0.6)
    2 = khởi động phác đồ sepsis ngay (p_event ≥ 0.6)

Lưu ý: trong bộ đề này các mạng KHÔNG có khối `body` (được phép lược bớt).

Câu hỏi cho tình huống này (giờ mới nhất = T):
- A1: Huyết áp trung bình MAP tại T có < 65 mmHg không? (có/không/không rõ)
- A2: Lactate tại T có > 2 mmol/L không? (có/không/không rõ)
- A3: Nhịp thở tại T có > 22 lần/phút không? (có/không/không rõ)
- A4: Tiểu cầu tại T có < 150 nghìn/µL không? (có/không/không rõ)
- A5: Nhóm nào có nhiều chỉ số vượt ngưỡng nhất tại T: "sinh hiệu" (MAP<65, SBP<100, thở>22, mạch>90, |thân nhiệt−37|>1, SpO2<92), "xét nghiệm tạng" (lactate>2, creatinine>1.2, tiểu cầu<150, bilirubin>1.2, |bạch cầu−8|>4, đường huyết>140), "khí máu – điện giải" (pH<7.35, HCO3<22, kiềm dư<−2, PaCO2<32, FiO2>0.4, BUN>20), hay "bằng nhau"?
- C1: Xác suất (0–100) bệnh nhân đang ở giai đoạn sepsis (trong vòng 6 giờ trước khởi phát hoặc đã khởi phát) tại T?
- D1: Hành động: 0 = theo dõi thường quy, 1 = đánh giá sepsis / làm thêm xét nghiệm, 2 = khởi động phác đồ sepsis ngay?

---
## Tình huống S34
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.103, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 3, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 0, "organ": 3, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "flips12": 4}, {"id": "organ", "k": 6, "code": "?00111", "trigrams": [null, 7], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [4, 5, 6], "moving": [5], "missing": [1], "flips12": 2}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "moving": [6], "missing": [1, 2, 3, 4, 5], "flips12": 1}]}
```

---
## Tình huống S13
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.172, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 2, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "moving": [3], "flips12": 2}, {"id": "organ", "k": 6, "code": "?00?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "moving": [6], "missing": [1, 4], "flips12": 1}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S12
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.217, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 2, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 2, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "moving": [4], "flips12": 13}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [6], "missing": [1, 4], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S06
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.148, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 4, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 0, "organ": 3, "gas": 1}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [4, 5], "flips12": 12}, {"id": "organ", "k": 6, "code": "111?00", "trigrams": [7, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [1, 2, 3], "missing": [4], "flips12": 5}, {"id": "gas", "k": 6, "code": "0??001", "trigrams": [null, 4], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "moving": [5], "missing": [2, 3], "flips12": 1}]}
```

---
## Tình huống S31
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.125, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 3, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 0, "organ": 2, "gas": 1}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "flips12": 1}, {"id": "organ", "k": 6, "code": "?00011", "trigrams": [null, 6], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5, 6], "moving": [2], "missing": [1], "flips12": 1}, {"id": "gas", "k": 6, "code": "1??000", "trigrams": [null, 0], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1], "moving": [6], "missing": [2, 3], "flips12": 1}]}
```

---
## Tình huống S21
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.14, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 4, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 2, "gas": 1}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "moving": [4], "flips12": 1}, {"id": "organ", "k": 6, "code": "?10?01", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 6], "moving": [2, 3], "missing": [1, 4], "flips12": 1}, {"id": "gas", "k": 6, "code": "?????1", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "moving": [6], "missing": [1, 2, 3, 4, 5], "flips12": 1}]}
```

---
## Tình huống S29
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.105, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 0, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "flips12": 2}, {"id": "organ", "k": 6, "code": "?01?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [3], "missing": [1, 4], "flips12": 2}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S38
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.2, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 7, "n_missing": 11, "nets_danger": {"vital": 0, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 1, "gas": 0}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "flips12": 4}, {"id": "organ", "k": 6, "code": "?????1", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [6], "missing": [1, 2, 3, 4, 5], "flips12": 0}, {"id": "gas", "k": 6, "code": "??????", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5, 6], "flips12": 0}]}
```

---
## Tình huống S08
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.056, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "000010", "trigrams": [0, 2], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [5], "flips12": 1}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "missing": [1, 4], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S17
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.516, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 4, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 2, "organ": 0, "gas": 2}, "nets_obs": {"vital": 6, "organ": 4, "gas": 4}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "000110", "trigrams": [0, 3], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4, 5], "flips12": 2}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "missing": [1, 4], "flips12": 1}, {"id": "gas", "k": 6, "code": "0??101", "trigrams": [null, 5], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [4, 6], "moving": [4, 5], "missing": [2, 3], "flips12": 0}]}
```

---
## Tình huống S32
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.973, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 6, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 2, "organ": 2, "gas": 2}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "moving": [2], "flips12": 4}, {"id": "organ", "k": 6, "code": "010?10", "trigrams": [2, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 5], "missing": [4], "flips12": 0}, {"id": "gas", "k": 6, "code": "1??001", "trigrams": [null, 4], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1, 6], "moving": [5], "missing": [2, 3], "flips12": 0}]}
```

---
## Tình huống S07
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.118, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 0, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 0, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": null}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "flips12": 0}, {"id": "organ", "k": 6, "code": "?00000", "trigrams": [null, 0], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [2], "missing": [1], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "moving": [6], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S40
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.984, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 7, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 3, "organ": 2, "gas": 2}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "011100", "trigrams": [6, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [2, 3, 4], "moving": [1], "flips12": 4}, {"id": "organ", "k": 6, "code": "010?10", "trigrams": [2, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 5], "missing": [4], "flips12": 0}, {"id": "gas", "k": 6, "code": "1??001", "trigrams": [null, 4], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1, 6], "moving": [5], "missing": [2, 3], "flips12": 0}]}
```

---
## Tình huống S01
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.062, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 0, "organ": 1, "gas": 0}, "nets_obs": {"vital": 5, "organ": 5, "gas": 4}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "00?000", "trigrams": [null, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "missing": [3], "flips12": 1}, {"id": "organ", "k": 6, "code": "?00001", "trigrams": [null, 4], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [6], "moving": [5], "missing": [1], "flips12": 2}, {"id": "gas", "k": 6, "code": "0??000", "trigrams": [null, 0], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "moving": [4], "missing": [2, 3], "flips12": 1}]}
```

---
## Tình huống S05
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.339, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 7, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 1, "organ": 4, "gas": 2}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000010", "trigrams": [0, 2], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [5], "moving": [5], "flips12": 7}, {"id": "organ", "k": 6, "code": "?11110", "trigrams": [null, 3], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 3, 4, 5], "moving": [6], "missing": [1], "flips12": 1}, {"id": "gas", "k": 6, "code": "1??001", "trigrams": [null, 4], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1, 6], "missing": [2, 3], "flips12": 0}]}
```

---
## Tình huống S16
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.123, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 5, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 2, "organ": 3, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "flips12": 2}, {"id": "organ", "k": 6, "code": "?11100", "trigrams": [null, 1], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 3, 4], "moving": [2, 6], "missing": [1], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "moving": [6], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S27
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.545, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 4, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 2, "organ": 2, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001010", "trigrams": [4, 2], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 5], "moving": [3], "flips12": 14}, {"id": "organ", "k": 6, "code": "?00?11", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5, 6], "missing": [1, 4], "flips12": 1}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S22
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.925, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 6, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 2, "organ": 3, "gas": 1}, "nets_obs": {"vital": 6, "organ": 6, "gas": 2}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "flips12": 3}, {"id": "organ", "k": 6, "code": "011001", "trigrams": [6, 4], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 3, 6], "moving": [6], "flips12": 1}, {"id": "gas", "k": 6, "code": "????01", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "moving": [5], "missing": [1, 2, 3, 4], "flips12": 0}]}
```

---
## Tình huống S02
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.121, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 3, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 1, "organ": 1, "gas": 1}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "flips12": 3}, {"id": "organ", "k": 6, "code": "?00001", "trigrams": [null, 4], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [6], "moving": [4], "missing": [1], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????1", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "moving": [6], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S14
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.631, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 1, "n_obs": 6, "n_missing": 12, "nets_danger": {"vital": 1, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 0, "gas": 0}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001000", "trigrams": [4, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3], "flips12": 5}, {"id": "organ", "k": 6, "code": "??????", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "missing": [1, 2, 3, 4, 5, 6], "flips12": 0}, {"id": "gas", "k": 6, "code": "??????", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5, 6], "flips12": 0}]}
```

---
## Tình huống S28
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.634, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 4, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 4, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 6, "gas": 2}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "110110", "trigrams": [3, 3], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [1, 2, 4, 5], "moving": [1], "flips12": 10}, {"id": "organ", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [6], "flips12": 0}, {"id": "gas", "k": 6, "code": "????00", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4], "flips12": 0}]}
```

---
## Tình huống S26
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.752, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 6, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 3, "organ": 1, "gas": 2}, "nets_obs": {"vital": 6, "organ": 4, "gas": 4}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001110", "trigrams": [4, 3], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4, 5], "flips12": 3}, {"id": "organ", "k": 6, "code": "?00?01", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [6], "missing": [1, 4], "flips12": 2}, {"id": "gas", "k": 6, "code": "0??101", "trigrams": [null, 5], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [4, 6], "moving": [4, 5], "missing": [2, 3], "flips12": 0}]}
```

---
## Tình huống S03
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.062, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 2, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 0, "organ": 2, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [3], "flips12": 0}, {"id": "organ", "k": 6, "code": "?00011", "trigrams": [null, 6], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5, 6], "moving": [2], "missing": [1], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S09
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.116, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 1, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "flips12": 2}, {"id": "organ", "k": 6, "code": "?00000", "trigrams": [null, 0], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "missing": [1], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S04
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.074, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 0, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 0, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": null}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [5], "flips12": 3}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [2], "missing": [1, 4], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S20
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.758, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 7, "n_obs": 16, "n_missing": 2, "nets_danger": {"vital": 1, "organ": 4, "gas": 2}, "nets_obs": {"vital": 6, "organ": 5, "gas": 5}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001000", "trigrams": [4, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3], "flips12": 9}, {"id": "organ", "k": 6, "code": "111?10", "trigrams": [7, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [1, 2, 3, 5], "moving": [6], "missing": [4], "flips12": 1}, {"id": "gas", "k": 6, "code": "0?1001", "trigrams": [null, 4], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [3, 6], "moving": [5], "missing": [2], "flips12": 1}]}
```

---
## Tình huống S37
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.146, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 0, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [4], "flips12": 6}, {"id": "organ", "k": 6, "code": "?00?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "missing": [1, 4], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S11
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.276, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 1, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001000", "trigrams": [4, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3], "moving": [3, 4], "flips12": 13}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [5], "missing": [1, 4], "flips12": 1}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S36
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.215, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "flips12": 1}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "missing": [1, 4], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S30
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.169, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 3, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 1, "organ": 2, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "moving": [1, 3], "flips12": 6}, {"id": "organ", "k": 6, "code": "?00110", "trigrams": [null, 3], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [4, 5], "missing": [1], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S33
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.37, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 5, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 2, "organ": 2, "gas": 1}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "moving": [3], "flips12": 6}, {"id": "organ", "k": 6, "code": "?10?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 5], "missing": [1, 4], "flips12": 1}, {"id": "gas", "k": 6, "code": "?????1", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S10
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.463, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 2, "n_obs": 17, "n_missing": 1, "nets_danger": {"vital": 1, "organ": 0, "gas": 1}, "nets_obs": {"vital": 6, "organ": 6, "gas": 5}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "moving": [4], "flips12": 6}, {"id": "organ", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [6], "flips12": 2}, {"id": "gas", "k": 6, "code": "0?0010", "trigrams": [null, 2], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [5], "missing": [2], "flips12": 0}]}
```

---
## Tình huống S23
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.617, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 4, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 3, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 4}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001110", "trigrams": [4, 3], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4, 5], "flips12": 1}, {"id": "organ", "k": 6, "code": "?00?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "moving": [6], "missing": [1, 4], "flips12": 2}, {"id": "gas", "k": 6, "code": "0??000", "trigrams": [null, 0], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "moving": [5], "missing": [2, 3], "flips12": 0}]}
```

---
## Tình huống S15
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.181, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 2, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "010000", "trigrams": [2, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [2], "moving": [4], "flips12": 7}, {"id": "organ", "k": 6, "code": "?00?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "missing": [1, 4], "flips12": 0}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S39
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.145, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 0, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [3], "flips12": 3}, {"id": "organ", "k": 6, "code": "?00?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "moving": [6], "missing": [1, 4], "flips12": 1}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0}]}
```

---
## Tình huống S25
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.928, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 6, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 2, "organ": 3, "gas": 1}, "nets_obs": {"vital": 6, "organ": 6, "gas": 2}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "moving": [3], "flips12": 6}, {"id": "organ", "k": 6, "code": "011001", "trigrams": [6, 4], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 3, 6], "moving": [6], "flips12": 1}, {"id": "gas", "k": 6, "code": "????01", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "moving": [5], "missing": [1, 2, 3, 4], "flips12": 0}]}
```

---
## Tình huống S35
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.055, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 4, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 2, "organ": 1, "gas": 1}, "nets_obs": {"vital": 6, "organ": 5, "gas": 3}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "flips12": 12}, {"id": "organ", "k": 6, "code": "?00010", "trigrams": [null, 2], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "moving": [3], "missing": [1], "flips12": 0}, {"id": "gas", "k": 6, "code": "1???00", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1], "missing": [2, 3, 4], "flips12": 0}]}
```

---
## Tình huống S18
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.788, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 2, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 1, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 3}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001000", "trigrams": [4, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3], "moving": [4], "flips12": 7}, {"id": "organ", "k": 6, "code": "000?10", "trigrams": [0, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "moving": [5], "missing": [4], "flips12": 1}, {"id": "gas", "k": 6, "code": "?0?0?0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 3, 5], "flips12": 0}]}
```

---
## Tình huống S24
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.446, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 11, "n_obs": 16, "n_missing": 2, "nets_danger": {"vital": 4, "organ": 4, "gas": 3}, "nets_obs": {"vital": 6, "organ": 6, "gas": 4}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "001111", "trigrams": [4, 7], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4, 5, 6], "flips12": 6}, {"id": "organ", "k": 6, "code": "110110", "trigrams": [3, 3], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [1, 2, 4, 5], "flips12": 4}, {"id": "gas", "k": 6, "code": "1??011", "trigrams": [null, 6], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1, 5, 6], "missing": [2, 3], "flips12": 0}]}
```

---
## Tình huống S19
```json
{"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.178, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 5, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 0, "organ": 3, "gas": 2}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [3], "flips12": 13}, {"id": "organ", "k": 6, "code": "010?11", "trigrams": [2, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 5, 6], "moving": [1], "missing": [4], "flips12": 3}, {"id": "gas", "k": 6, "code": "0??011", "trigrams": [null, 6], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [5, 6], "missing": [2, 3], "flips12": 3}]}
```