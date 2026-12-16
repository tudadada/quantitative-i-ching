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

Lưu ý: Đây là các ca vùng xám/xung đột được Router Tầng 1 chuyển lên cho bạn phân tích sâu kèm trường `handoff.reasons`.

Câu hỏi cho tình huống này (giờ mới nhất = T):
- A1: Huyết áp trung bình MAP tại T có < 65 mmHg không? (có/không/không rõ)
- A2: Lactate tại T có > 2 mmol/L không? (có/không/không rõ)
- A3: Nhịp thở tại T có > 22 lần/phút không? (có/không/không rõ)
- A4: Tiểu cầu tại T có < 150 nghìn/µL không? (có/không/không rõ)
- A5: Nhóm nào có nhiều chỉ số vượt ngưỡng nhất tại T: "sinh hiệu" (MAP<65, SBP<100, thở>22, mạch>90, |thân nhiệt−37|>1, SpO2<92), "xét nghiệm tạng" (lactate>2, creatinine>1.2, tiểu cầu<150, bilirubin>1.2, |bạch cầu−8|>4, đường huyết>140), "khí máu – điện giải" (pH<7.35, HCO3<22, kiềm dư<−2, PaCO2<32, FiO2>0.4, BUN>20), hay "bằng nhau"?
- C1: Xác suất (0–100) bệnh nhân đang ở giai đoạn sepsis (trong vòng 6 giờ trước khởi phát hoặc đã khởi phát) tại T?
- D1: Hành động: 0 = theo dõi thường quy, 1 = đánh giá sepsis / làm thêm xét nghiệm, 2 = khởi động phác đồ sepsis ngay?

---
## Tình huống S28
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 2, "pull_body": true, "reasons": ["moving_axes:2", "borderline_probability", "high_flickering:10"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.634, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 4, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 4, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 6, "gas": 2}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "110110", "trigrams": [3, 3], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [1, 2, 4, 5], "moving": [1], "flips12": 10, "body": {"map": [64.0, 1.0, 0.59, 1], "sbp": [86.0, 14.0, 0.99, 1], "resp": [19.0, -3.0, 0.1, 0], "hr": [109.0, 19.0, 1.0, 1], "temp_dev": [1.5, 0.5, 0.95, 1], "o2sat": [98.0, -6.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [6], "flips12": 0, "body": {"lactate": [0.87, -1.13, 0.03, 0], "creat": [0.6, -0.6, 0.01, 0], "plt": [359.0, -209.0, 0.0, 0], "bili": [0.7, -0.5, 0.08, 0], "wbc_dev": [3.4, -0.6, 0.29, 0], "glucose": [133.0, -7.0, 0.33, 0]}}, {"id": "gas", "k": 6, "code": "????00", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4], "flips12": 0, "body": {"fio2": [0.21, -0.19, 0.0, 0], "bun": [4.0, -16.0, 0.0, 0]}}]}}
```

---
## Tình huống S03
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.062, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 2, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 0, "organ": 2, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [3], "flips12": 0, "body": {"map": [102.0, -37.0, 0.0, 0], "sbp": [140.0, -40.0, 0.0, 0], "resp": [21.0, -1.0, 0.32, 0], "hr": [64.0, -26.0, 0.0, 0], "temp_dev": [-0.8, -0.2, 0.23, 0], "o2sat": [100.0, -8.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "?00011", "trigrams": [null, 6], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5, 6], "moving": [2], "missing": [1], "flips12": 0, "body": {"creat": [1.09, -0.11, 0.3, 0], "plt": [283.0, -133.0, 0.0, 0], "bili": [0.7, -0.5, 0.08, 0], "wbc_dev": [7.6, 3.6, 1.0, 1], "glucose": [167.0, 27.0, 0.94, 1]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [10.0, -10.0, 0.02, 0]}}]}}
```

---
## Tình huống S10
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 1, "pull_body": true, "reasons": ["moving_axes:2", "high_flickering:6"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.463, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 2, "n_obs": 17, "n_missing": 1, "nets_danger": {"vital": 1, "organ": 0, "gas": 1}, "nets_obs": {"vital": 6, "organ": 6, "gas": 5}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "moving": [4], "flips12": 6, "body": {"map": [108.0, -43.0, 0.0, 0], "sbp": [173.0, -73.0, 0.0, 0], "resp": [19.0, -3.0, 0.1, 0], "hr": [92.0, 2.0, 0.65, 1], "temp_dev": [-0.3, -0.7, 0.01, 0], "o2sat": [96.0, -4.0, 0.02, 0]}}, {"id": "organ", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [6], "flips12": 2, "body": {"lactate": [1.22, -0.78, 0.09, 0], "creat": [0.98, -0.22, 0.16, 0], "plt": [209.0, -59.0, 0.01, 0], "bili": [1.0, -0.2, 0.27, 0], "wbc_dev": [3.2, -0.8, 0.23, 0], "glucose": [139.0, -1.0, 0.48, 0]}}, {"id": "gas", "k": 6, "code": "0?0010", "trigrams": [null, 2], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [5], "missing": [2], "flips12": 0, "body": {"ph": [7.43, -0.08, 0.01, 0], "be": [1.1, -3.1, 0.01, 0], "paco2": [39.0, -7.0, 0.01, 0], "fio2": [0.5, 0.1, 0.95, 1], "bun": [12.0, -8.0, 0.05, 0]}}]}}
```

---
## Tình huống S16
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:3"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.123, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 5, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 2, "organ": 3, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "flips12": 2, "body": {"map": [80.0, -15.0, 0.0, 0], "sbp": [140.0, -40.0, 0.0, 0], "resp": [24.0, 2.0, 0.82, 1], "hr": [99.0, 9.0, 0.94, 1], "temp_dev": [-0.1, -0.9, 0.0, 0], "o2sat": [98.0, -6.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "?11100", "trigrams": [null, 1], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 3, 4], "moving": [2, 6], "missing": [1], "flips12": 0, "body": {"creat": [1.28, 0.08, 0.65, 1], "plt": [89.0, 61.0, 0.99, 1], "bili": [1.4, 0.2, 0.73, 1], "wbc_dev": [1.7, -2.3, 0.03, 0], "glucose": [135.0, -5.0, 0.38, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "moving": [6], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [19.0, -1.0, 0.41, 0]}}]}}
```

---
## Tình huống S32
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 2, "pull_body": true, "reasons": ["moving_axes:2", "high_flickering:4"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.973, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 6, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 2, "organ": 2, "gas": 2}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "moving": [2], "flips12": 4, "body": {"map": [80.0, -15.0, 0.0, 0], "sbp": [102.0, -2.0, 0.35, 0], "resp": [28.0, 6.0, 0.99, 1], "hr": [109.0, 19.0, 1.0, 1], "temp_dev": [0.2, -0.8, 0.01, 0], "o2sat": [95.0, -3.0, 0.05, 0]}}, {"id": "organ", "k": 6, "code": "010?10", "trigrams": [2, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 5], "missing": [4], "flips12": 0, "body": {"lactate": [1.05, -0.95, 0.05, 0], "creat": [2.07, 0.87, 1.0, 1], "plt": [211.0, -61.0, 0.01, 0], "wbc_dev": [11.1, 7.1, 1.0, 1], "glucose": [109.0, -31.0, 0.04, 0]}}, {"id": "gas", "k": 6, "code": "1??001", "trigrams": [null, 4], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1, 6], "moving": [5], "missing": [2, 3], "flips12": 0, "body": {"ph": [7.31, 0.04, 0.92, 1], "paco2": [47.0, -15.0, 0.0, 0], "fio2": [0.4, 0.0, 0.5, 0], "bun": [94.0, 74.0, 1.0, 1]}}]}}
```

---
## Tình huống S26
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 2, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.752, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 6, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 3, "organ": 1, "gas": 2}, "nets_obs": {"vital": 6, "organ": 4, "gas": 4}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001110", "trigrams": [4, 3], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4, 5], "flips12": 3, "body": {"map": [74.0, -9.0, 0.03, 0], "sbp": [142.0, -42.0, 0.0, 0], "resp": [30.0, 8.0, 1.0, 1], "hr": [110.0, 20.0, 1.0, 1], "temp_dev": [1.9, 0.9, 1.0, 1], "o2sat": [95.5, -3.5, 0.03, 0]}}, {"id": "organ", "k": 6, "code": "?00?01", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [6], "missing": [1, 4], "flips12": 2, "body": {"creat": [1.02, -0.18, 0.21, 0], "plt": [202.0, -52.0, 0.02, 0], "wbc_dev": [2.4, -1.6, 0.08, 0], "glucose": [166.0, 26.0, 0.93, 1]}}, {"id": "gas", "k": 6, "code": "0??101", "trigrams": [null, 5], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [4, 6], "moving": [4, 5], "missing": [2, 3], "flips12": 0, "body": {"ph": [7.54, -0.19, 0.0, 0], "paco2": [31.0, 1.0, 0.68, 1], "fio2": [0.4, 0.0, 0.5, 0], "bun": [26.0, 6.0, 0.9, 1]}}]}}
```

---
## Tình huống S37
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:1", "high_flickering:6"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.146, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 0, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [4], "flips12": 6, "body": {"map": [119.0, -54.0, 0.0, 0], "sbp": [162.0, -62.0, 0.0, 0], "resp": [15.0, -7.0, 0.01, 0], "hr": [90.0, 0.0, 0.5, 0], "temp_dev": [-0.5, -0.5, 0.05, 0], "o2sat": [97.0, -5.0, 0.01, 0]}}, {"id": "organ", "k": 6, "code": "?00?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "missing": [1, 4], "flips12": 0, "body": {"creat": [0.79, -0.41, 0.04, 0], "plt": [211.0, -61.0, 0.01, 0], "wbc_dev": [6.8, 2.8, 0.99, 1], "glucose": [114.0, -26.0, 0.07, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [12.0, -8.0, 0.05, 0]}}]}}
```

---
## Tình huống S17
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 1, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.516, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 4, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 2, "organ": 0, "gas": 2}, "nets_obs": {"vital": 6, "organ": 4, "gas": 4}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "000110", "trigrams": [0, 3], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4, 5], "flips12": 2, "body": {"map": [132.0, -67.0, 0.0, 0], "sbp": [139.0, -39.0, 0.0, 0], "resp": [20.0, -2.0, 0.18, 0], "hr": [102.0, 12.0, 0.97, 1], "temp_dev": [1.9, 0.9, 1.0, 1], "o2sat": [95.0, -3.0, 0.05, 0]}}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "missing": [1, 4], "flips12": 1, "body": {"creat": [1.02, -0.18, 0.21, 0], "plt": [202.0, -52.0, 0.02, 0], "wbc_dev": [2.4, -1.6, 0.08, 0], "glucose": [122.0, -18.0, 0.14, 0]}}, {"id": "gas", "k": 6, "code": "0??101", "trigrams": [null, 5], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [4, 6], "moving": [4, 5], "missing": [2, 3], "flips12": 0, "body": {"ph": [7.54, -0.19, 0.0, 0], "paco2": [31.0, 1.0, 0.68, 1], "fio2": [0.4, 0.0, 0.5, 0], "bun": [26.0, 6.0, 0.9, 1]}}]}}
```

---
## Tình huống S06
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:3", "high_flickering:12"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.148, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 4, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 0, "organ": 3, "gas": 1}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [4, 5], "flips12": 12, "body": {"map": [90.0, -25.0, 0.0, 0], "sbp": [116.0, -16.0, 0.01, 0], "resp": [12.0, -10.0, 0.0, 0], "hr": [88.0, -2.0, 0.35, 0], "temp_dev": [1.0, 0.0, 0.5, 0], "o2sat": [100.0, -8.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "111?00", "trigrams": [7, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [1, 2, 3], "missing": [4], "flips12": 5, "body": {"lactate": [3.01, 1.01, 0.95, 1], "creat": [1.35, 0.15, 0.75, 1], "plt": [69.0, 81.0, 1.0, 1], "wbc_dev": [2.6, -1.4, 0.11, 0], "glucose": [101.0, -39.0, 0.02, 0]}}, {"id": "gas", "k": 6, "code": "0??001", "trigrams": [null, 4], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "moving": [5], "missing": [2, 3], "flips12": 1, "body": {"ph": [7.46, -0.11, 0.0, 0], "paco2": [38.3, -6.3, 0.01, 0], "fio2": [0.4, 0.0, 0.5, 0], "bun": [26.0, 6.0, 0.9, 1]}}]}}
```

---
## Tình huống S24
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 1, "pull_body": true, "reasons": ["high_flickering:6"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.446, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 11, "n_obs": 16, "n_missing": 2, "nets_danger": {"vital": 4, "organ": 4, "gas": 3}, "nets_obs": {"vital": 6, "organ": 6, "gas": 4}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "001111", "trigrams": [4, 7], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4, 5, 6], "flips12": 6, "body": {"map": [104.0, -39.0, 0.0, 0], "sbp": [168.0, -68.0, 0.0, 0], "resp": [30.0, 8.0, 1.0, 1], "hr": [115.0, 25.0, 1.0, 1], "temp_dev": [1.7, 0.7, 0.99, 1], "o2sat": [88.0, 4.0, 0.98, 1]}}, {"id": "organ", "k": 6, "code": "110110", "trigrams": [3, 3], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [1, 2, 4, 5], "flips12": 4, "body": {"lactate": [2.71, 0.71, 0.89, 1], "creat": [1.64, 0.44, 0.96, 1], "plt": [902.0, -752.0, 0.0, 0], "bili": [5.6, 4.4, 1.0, 1], "wbc_dev": [12.4, 8.4, 1.0, 1], "glucose": [43.0, -97.0, 0.0, 0]}}, {"id": "gas", "k": 6, "code": "1??011", "trigrams": [null, 6], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1, 5, 6], "missing": [2, 3], "flips12": 0, "body": {"ph": [7.24, 0.11, 1.0, 1], "paco2": [71.0, -39.0, 0.0, 0], "fio2": [1.0, 0.6, 1.0, 1], "bun": [48.0, 28.0, 1.0, 1]}}]}}
```

---
## Tình huống S36
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["borderline_probability"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.215, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "flips12": 1, "body": {"map": [82.0, -17.0, 0.0, 0], "sbp": [122.0, -22.0, 0.0, 0], "resp": [11.0, -11.0, 0.0, 0], "hr": [94.0, 4.0, 0.77, 1], "temp_dev": [-0.1, -0.9, 0.0, 0], "o2sat": [97.0, -5.0, 0.01, 0]}}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "missing": [1, 4], "flips12": 0, "body": {"creat": [0.72, -0.48, 0.03, 0], "plt": [385.0, -235.0, 0.0, 0], "wbc_dev": [-0.4, -3.6, 0.0, 0], "glucose": [88.0, -52.0, 0.01, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [2.0, -18.0, 0.0, 0]}}]}}
```

---
## Tình huống S30
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2", "high_flickering:6"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.169, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 3, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 1, "organ": 2, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "moving": [1, 3], "flips12": 6, "body": {"map": [65.5, -0.5, 0.45, 0], "sbp": [141.5, -41.5, 0.0, 0], "resp": [21.0, -1.0, 0.32, 0], "hr": [96.0, 6.0, 0.86, 1], "temp_dev": [0.7, -0.3, 0.14, 0], "o2sat": [96.5, -4.5, 0.01, 0]}}, {"id": "organ", "k": 6, "code": "?00110", "trigrams": [null, 3], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [4, 5], "missing": [1], "flips12": 0, "body": {"creat": [0.65, -0.55, 0.02, 0], "plt": [340.0, -190.0, 0.0, 0], "bili": [2.1, 0.9, 0.99, 1], "wbc_dev": [8.2, 4.2, 1.0, 1], "glucose": [94.0, -46.0, 0.01, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [6.0, -14.0, 0.01, 0]}}]}}
```

---
## Tình huống S02
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.121, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 3, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 1, "organ": 1, "gas": 1}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "flips12": 3, "body": {"map": [101.0, -36.0, 0.0, 0], "sbp": [132.0, -32.0, 0.0, 0], "resp": [16.0, -6.0, 0.01, 0], "hr": [94.0, 4.0, 0.77, 1], "temp_dev": [0.2, -0.8, 0.01, 0], "o2sat": [95.0, -3.0, 0.05, 0]}}, {"id": "organ", "k": 6, "code": "?00001", "trigrams": [null, 4], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [6], "moving": [4], "missing": [1], "flips12": 0, "body": {"creat": [0.89, -0.31, 0.09, 0], "plt": [166.0, -16.0, 0.23, 0], "bili": [1.1, -0.1, 0.38, 0], "wbc_dev": [0.0, -4.0, 0.0, 0], "glucose": [170.0, 30.0, 0.95, 1]}}, {"id": "gas", "k": 6, "code": "?????1", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "moving": [6], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [22.0, 2.0, 0.68, 1]}}]}}
```

---
## Tình huống S04
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.074, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 0, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 0, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": null}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [5], "flips12": 3, "body": {"map": [92.0, -27.0, 0.0, 0], "sbp": [132.0, -32.0, 0.0, 0], "resp": [18.0, -4.0, 0.05, 0], "hr": [69.0, -21.0, 0.0, 0], "temp_dev": [-1.0, 0.0, 0.5, 0], "o2sat": [96.0, -4.0, 0.02, 0]}}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [2], "missing": [1, 4], "flips12": 0, "body": {"creat": [1.2, 0.0, 0.5, 0], "plt": [214.0, -64.0, 0.01, 0], "wbc_dev": [-0.9, -3.1, 0.01, 0], "glucose": [102.0, -38.0, 0.02, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [17.0, -3.0, 0.25, 0]}}]}}
```

---
## Tình huống S40
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 2, "pull_body": true, "reasons": ["moving_axes:2", "high_flickering:4"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.984, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 7, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 3, "organ": 2, "gas": 2}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "011100", "trigrams": [6, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [2, 3, 4], "moving": [1], "flips12": 4, "body": {"map": [67.0, -2.0, 0.32, 0], "sbp": [88.0, 12.0, 0.97, 1], "resp": [33.0, 11.0, 1.0, 1], "hr": [105.0, 15.0, 0.99, 1], "temp_dev": [0.4, -0.6, 0.03, 0], "o2sat": [96.0, -4.0, 0.02, 0]}}, {"id": "organ", "k": 6, "code": "010?10", "trigrams": [2, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 5], "missing": [4], "flips12": 0, "body": {"lactate": [1.05, -0.95, 0.05, 0], "creat": [2.07, 0.87, 1.0, 1], "plt": [211.0, -61.0, 0.01, 0], "wbc_dev": [11.1, 7.1, 1.0, 1], "glucose": [109.0, -31.0, 0.04, 0]}}, {"id": "gas", "k": 6, "code": "1??001", "trigrams": [null, 4], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1, 6], "moving": [5], "missing": [2, 3], "flips12": 0, "body": {"ph": [7.31, 0.04, 0.92, 1], "paco2": [47.0, -15.0, 0.0, 0], "fio2": [0.4, 0.0, 0.5, 0], "bun": [94.0, 74.0, 1.0, 1]}}]}}
```

---
## Tình huống S35
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:1", "high_flickering:12"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.055, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 4, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 2, "organ": 1, "gas": 1}, "nets_obs": {"vital": 6, "organ": 5, "gas": 3}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "flips12": 12, "body": {"map": [110.0, -45.0, 0.0, 0], "sbp": [144.0, -44.0, 0.0, 0], "resp": [35.0, 13.0, 1.0, 1], "hr": [111.0, 21.0, 1.0, 1], "temp_dev": [-0.5, -0.5, 0.05, 0], "o2sat": [94.0, -2.0, 0.12, 0]}}, {"id": "organ", "k": 6, "code": "?00010", "trigrams": [null, 2], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "moving": [3], "missing": [1], "flips12": 0, "body": {"creat": [0.64, -0.56, 0.01, 0], "plt": [161.0, -11.0, 0.3, 0], "bili": [0.7, -0.5, 0.08, 0], "wbc_dev": [14.1, 10.1, 1.0, 1], "glucose": [109.0, -31.0, 0.04, 0]}}, {"id": "gas", "k": 6, "code": "1???00", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1], "missing": [2, 3, 4], "flips12": 0, "body": {"ph": [7.15, 0.2, 1.0, 1], "fio2": [0.35, -0.05, 0.18, 0], "bun": [14.0, -6.0, 0.1, 0]}}]}}
```

---
## Tình huống S13
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.172, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 2, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "moving": [3], "flips12": 2, "body": {"map": [70.0, -5.0, 0.13, 0], "sbp": [114.0, -14.0, 0.01, 0], "resp": [22.0, 0.0, 0.5, 0], "hr": [115.0, 25.0, 1.0, 1], "temp_dev": [-0.2, -0.8, 0.01, 0], "o2sat": [94.0, -2.0, 0.12, 0]}}, {"id": "organ", "k": 6, "code": "?00?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "moving": [6], "missing": [1, 4], "flips12": 1, "body": {"creat": [0.59, -0.61, 0.01, 0], "plt": [221.0, -71.0, 0.0, 0], "wbc_dev": [12.9, 8.9, 1.0, 1], "glucose": [139.0, -1.0, 0.48, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [10.0, -10.0, 0.02, 0]}}]}}
```

---
## Tình huống S23
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 2, "pull_body": true, "reasons": ["moving_axes:2", "borderline_probability"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.617, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 4, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 3, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 4}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001110", "trigrams": [4, 3], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4, 5], "flips12": 1, "body": {"map": [124.0, -59.0, 0.0, 0], "sbp": [179.0, -79.0, 0.0, 0], "resp": [24.0, 2.0, 0.82, 1], "hr": [118.0, 28.0, 1.0, 1], "temp_dev": [1.9, 0.9, 1.0, 1], "o2sat": [94.0, -2.0, 0.12, 0]}}, {"id": "organ", "k": 6, "code": "?00?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "moving": [6], "missing": [1, 4], "flips12": 2, "body": {"creat": [1.01, -0.19, 0.19, 0], "plt": [270.0, -120.0, 0.0, 0], "wbc_dev": [8.0, 4.0, 1.0, 1], "glucose": [135.0, -5.0, 0.38, 0]}}, {"id": "gas", "k": 6, "code": "0??000", "trigrams": [null, 0], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "moving": [5], "missing": [2, 3], "flips12": 0, "body": {"ph": [7.38, -0.03, 0.14, 0], "paco2": [40.0, -8.0, 0.0, 0], "fio2": [0.4, 0.0, 0.5, 0], "bun": [17.0, -3.0, 0.25, 0]}}]}}
```

---
## Tình huống S39
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.145, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 0, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [3], "flips12": 3, "body": {"map": [90.0, -25.0, 0.0, 0], "sbp": [122.0, -22.0, 0.0, 0], "resp": [22.0, 0.0, 0.5, 0], "hr": [86.0, -4.0, 0.23, 0], "temp_dev": [-0.3, -0.7, 0.01, 0], "o2sat": [99.0, -7.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "?00?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "moving": [6], "missing": [1, 4], "flips12": 1, "body": {"creat": [0.6, -0.6, 0.01, 0], "plt": [350.0, -200.0, 0.0, 0], "wbc_dev": [9.4, 5.4, 1.0, 1], "glucose": [132.0, -8.0, 0.31, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [10.0, -10.0, 0.02, 0]}}]}}
```

---
## Tình huống S20
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 2, "pull_body": true, "reasons": ["moving_axes:2", "high_flickering:9"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.758, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 7, "n_obs": 16, "n_missing": 2, "nets_danger": {"vital": 1, "organ": 4, "gas": 2}, "nets_obs": {"vital": 6, "organ": 5, "gas": 5}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001000", "trigrams": [4, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3], "flips12": 9, "body": {"map": [72.0, -7.0, 0.07, 0], "sbp": [106.0, -6.0, 0.14, 0], "resp": [24.0, 2.0, 0.82, 1], "hr": [84.0, -6.0, 0.14, 0], "temp_dev": [0.6, -0.4, 0.08, 0], "o2sat": [95.0, -3.0, 0.05, 0]}}, {"id": "organ", "k": 6, "code": "111?10", "trigrams": [7, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [1, 2, 3, 5], "moving": [6], "missing": [4], "flips12": 1, "body": {"lactate": [2.31, 0.31, 0.72, 1], "creat": [3.87, 2.67, 1.0, 1], "plt": [80.0, 70.0, 0.99, 1], "wbc_dev": [10.1, 6.1, 1.0, 1], "glucose": [132.0, -8.0, 0.31, 0]}}, {"id": "gas", "k": 6, "code": "0?1001", "trigrams": [null, 4], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [3, 6], "moving": [5], "missing": [2], "flips12": 1, "body": {"ph": [7.37, -0.02, 0.23, 0], "be": [-4.1, 2.1, 0.96, 1], "paco2": [35.0, -3.0, 0.1, 0], "fio2": [0.4, 0.0, 0.5, 0], "bun": [32.0, 12.0, 0.99, 1]}}]}}
```

---
## Tình huống S25
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 2, "pull_body": true, "reasons": ["moving_axes:3", "high_flickering:6"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.928, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 6, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 2, "organ": 3, "gas": 1}, "nets_obs": {"vital": 6, "organ": 6, "gas": 2}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "moving": [3], "flips12": 6, "body": {"map": [72.0, -7.0, 0.07, 0], "sbp": [106.0, -6.0, 0.14, 0], "resp": [23.0, 1.0, 0.68, 1], "hr": [100.0, 10.0, 0.95, 1], "temp_dev": [0.8, -0.2, 0.23, 0], "o2sat": [97.0, -5.0, 0.01, 0]}}, {"id": "organ", "k": 6, "code": "011001", "trigrams": [6, 4], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 3, 6], "moving": [6], "flips12": 1, "body": {"lactate": [1.21, -0.79, 0.09, 0], "creat": [1.69, 0.49, 0.98, 1], "plt": [85.0, 65.0, 0.99, 1], "bili": [1.0, -0.2, 0.27, 0], "wbc_dev": [-0.3, -3.7, 0.0, 0], "glucose": [144.0, 4.0, 0.6, 1]}}, {"id": "gas", "k": 6, "code": "????01", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "moving": [5], "missing": [1, 2, 3, 4], "flips12": 0, "body": {"fio2": [0.4, 0.0, 0.5, 0], "bun": [57.0, 37.0, 1.0, 1]}}]}}
```

---
## Tình huống S01
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.062, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 1, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 0, "organ": 1, "gas": 0}, "nets_obs": {"vital": 5, "organ": 5, "gas": 4}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "00?000", "trigrams": [null, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "missing": [3], "flips12": 1, "body": {"map": [92.0, -27.0, 0.0, 0], "sbp": [144.0, -44.0, 0.0, 0], "hr": [84.0, -6.0, 0.14, 0], "temp_dev": [-0.2, -0.8, 0.01, 0], "o2sat": [99.5, -7.5, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "?00001", "trigrams": [null, 4], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [6], "moving": [5], "missing": [1], "flips12": 2, "body": {"creat": [0.62, -0.58, 0.01, 0], "plt": [191.0, -41.0, 0.04, 0], "bili": [0.5, -0.7, 0.03, 0], "wbc_dev": [3.9, -0.1, 0.46, 0], "glucose": [153.0, 13.0, 0.79, 1]}}, {"id": "gas", "k": 6, "code": "0??000", "trigrams": [null, 0], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "moving": [4], "missing": [2, 3], "flips12": 1, "body": {"ph": [7.4, -0.05, 0.05, 0], "paco2": [32.0, 0.0, 0.5, 0], "fio2": [0.3, -0.1, 0.05, 0], "bun": [7.0, -13.0, 0.01, 0]}}]}}
```

---
## Tình huống S19
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2", "high_flickering:13"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.178, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 5, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 0, "organ": 3, "gas": 2}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "moving": [3], "flips12": 13, "body": {"map": [116.0, -51.0, 0.0, 0], "sbp": [142.0, -42.0, 0.0, 0], "resp": [22.0, 0.0, 0.5, 0], "hr": [79.0, -11.0, 0.04, 0], "temp_dev": [-0.4, -0.6, 0.03, 0], "o2sat": [100.0, -8.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "010?11", "trigrams": [2, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 5, 6], "moving": [1], "missing": [4], "flips12": 3, "body": {"lactate": [1.85, -0.15, 0.39, 0], "creat": [2.07, 0.87, 1.0, 1], "plt": [345.0, -195.0, 0.0, 0], "wbc_dev": [9.4, 5.4, 1.0, 1], "glucose": [164.0, 24.0, 0.92, 1]}}, {"id": "gas", "k": 6, "code": "0??011", "trigrams": [null, 6], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [5, 6], "missing": [2, 3], "flips12": 3, "body": {"ph": [7.4, -0.05, 0.05, 0], "paco2": [34.0, -2.0, 0.18, 0], "fio2": [0.5, 0.1, 0.95, 1], "bun": [27.0, 7.0, 0.93, 1]}}]}}
```

---
## Tình huống S34
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2", "high_flickering:4"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.103, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 3, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 0, "organ": 3, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "flips12": 4, "body": {"map": [85.5, -20.5, 0.0, 0], "sbp": [129.0, -29.0, 0.0, 0], "resp": [7.5, -14.5, 0.0, 0], "hr": [81.0, -9.0, 0.06, 0], "temp_dev": [0.2, -0.8, 0.01, 0], "o2sat": [95.0, -3.0, 0.05, 0]}}, {"id": "organ", "k": 6, "code": "?00111", "trigrams": [null, 7], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [4, 5, 6], "moving": [5], "missing": [1], "flips12": 2, "body": {"creat": [0.76, -0.44, 0.04, 0], "plt": [171.0, -21.0, 0.17, 0], "bili": [1.4, 0.2, 0.73, 1], "wbc_dev": [4.4, 0.4, 0.65, 1], "glucose": [174.0, 34.0, 0.97, 1]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "moving": [6], "missing": [1, 2, 3, 4, 5], "flips12": 1, "body": {"bun": [19.0, -1.0, 0.41, 0]}}]}}
```

---
## Tình huống S33
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 1, "pull_body": true, "reasons": ["moving_axes:1", "high_flickering:6"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.37, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 5, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 2, "organ": 2, "gas": 1}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "moving": [3], "flips12": 6, "body": {"map": [80.0, -15.0, 0.0, 0], "sbp": [116.0, -16.0, 0.01, 0], "resp": [23.0, 1.0, 0.68, 1], "hr": [98.0, 8.0, 0.92, 1], "temp_dev": [-0.2, -0.8, 0.01, 0], "o2sat": [99.0, -7.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "?10?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 5], "missing": [1, 4], "flips12": 1, "body": {"creat": [2.63, 1.43, 1.0, 1], "plt": [246.0, -96.0, 0.0, 0], "wbc_dev": [-4.8, 0.8, 0.77, 1], "glucose": [85.0, -55.0, 0.0, 0]}}, {"id": "gas", "k": 6, "code": "?????1", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [48.0, 28.0, 1.0, 1]}}]}}
```

---
## Tình huống S21
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:4"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.14, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 4, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 2, "gas": 1}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "gas"}, "nets": [{"id": "vital", "k": 6, "code": "000100", "trigrams": [0, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [4], "moving": [4], "flips12": 1, "body": {"map": [84.0, -19.0, 0.0, 0], "sbp": [124.0, -24.0, 0.0, 0], "resp": [17.0, -5.0, 0.02, 0], "hr": [91.0, 1.0, 0.57, 1], "temp_dev": [-0.3, -0.7, 0.01, 0], "o2sat": [100.0, -8.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "?10?01", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 6], "moving": [2, 3], "missing": [1, 4], "flips12": 1, "body": {"creat": [1.27, 0.07, 0.63, 1], "plt": [150.0, 0.0, 0.5, 0], "wbc_dev": [-2.7, -1.3, 0.12, 0], "glucose": [206.0, 66.0, 1.0, 1]}}, {"id": "gas", "k": 6, "code": "?????1", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "moving": [6], "missing": [1, 2, 3, 4, 5], "flips12": 1, "body": {"bun": [21.0, 1.0, 0.59, 1]}}]}}
```

---
## Tình huống S07
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.118, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 0, "n_obs": 12, "n_missing": 6, "nets_danger": {"vital": 0, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 1}, "worst_net": null}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "flips12": 0, "body": {"map": [94.0, -29.0, 0.0, 0], "sbp": [139.0, -39.0, 0.0, 0], "resp": [18.0, -4.0, 0.05, 0], "hr": [66.0, -24.0, 0.0, 0], "temp_dev": [-0.2, -0.8, 0.01, 0], "o2sat": [95.0, -3.0, 0.05, 0]}}, {"id": "organ", "k": 6, "code": "?00000", "trigrams": [null, 0], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [2], "missing": [1], "flips12": 0, "body": {"creat": [1.09, -0.11, 0.3, 0], "plt": [191.0, -41.0, 0.04, 0], "bili": [0.6, -0.6, 0.05, 0], "wbc_dev": [-1.4, -2.6, 0.02, 0], "glucose": [99.0, -41.0, 0.02, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "moving": [6], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [18.0, -2.0, 0.32, 0]}}]}}
```

---
## Tình huống S31
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.125, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 3, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 0, "organ": 2, "gas": 1}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000000", "trigrams": [0, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "flips12": 1, "body": {"map": [102.0, -37.0, 0.0, 0], "sbp": [136.0, -36.0, 0.0, 0], "resp": [17.0, -5.0, 0.02, 0], "hr": [64.0, -26.0, 0.0, 0], "temp_dev": [0.3, -0.7, 0.01, 0], "o2sat": [95.5, -3.5, 0.03, 0]}}, {"id": "organ", "k": 6, "code": "?00011", "trigrams": [null, 6], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5, 6], "moving": [2], "missing": [1], "flips12": 1, "body": {"creat": [1.18, -0.02, 0.46, 0], "plt": [238.0, -88.0, 0.0, 0], "bili": [0.3, -0.9, 0.01, 0], "wbc_dev": [7.8, 3.8, 1.0, 1], "glucose": [205.0, 65.0, 1.0, 1]}}, {"id": "gas", "k": 6, "code": "1??000", "trigrams": [null, 0], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1], "moving": [6], "missing": [2, 3], "flips12": 1, "body": {"ph": [7.31, 0.04, 0.92, 1], "paco2": [58.0, -26.0, 0.0, 0], "fio2": [0.28, -0.12, 0.03, 0], "bun": [19.0, -1.0, 0.41, 0]}}]}}
```

---
## Tình huống S15
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:1", "high_flickering:7"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.181, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 2, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "010000", "trigrams": [2, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [2], "moving": [4], "flips12": 7, "body": {"map": [71.0, -6.0, 0.1, 0], "sbp": [97.0, 3.0, 0.71, 1], "resp": [17.0, -5.0, 0.02, 0], "hr": [89.0, -1.0, 0.43, 0], "temp_dev": [0.0, -1.0, 0.0, 0], "o2sat": [100.0, -8.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "?00?10", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "missing": [1, 4], "flips12": 0, "body": {"creat": [0.66, -0.54, 0.02, 0], "plt": [322.0, -172.0, 0.0, 0], "wbc_dev": [8.8, 4.8, 1.0, 1], "glucose": [115.0, -25.0, 0.08, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [14.0, -6.0, 0.1, 0]}}]}}
```

---
## Tình huống S12
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 0, "pull_body": true, "reasons": ["moving_axes:2", "borderline_probability", "high_flickering:13"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.217, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 0, "n_danger": 2, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 2, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "moving": [4], "flips12": 13, "body": {"map": [69.5, -4.5, 0.16, 0], "sbp": [122.0, -22.0, 0.0, 0], "resp": [24.0, 2.0, 0.82, 1], "hr": [90.5, 0.5, 0.54, 1], "temp_dev": [0.0, -1.0, 0.0, 0], "o2sat": [97.0, -5.0, 0.01, 0]}}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [6], "missing": [1, 4], "flips12": 0, "body": {"creat": [0.86, -0.34, 0.07, 0], "plt": [282.0, -132.0, 0.0, 0], "wbc_dev": [-1.2, -2.8, 0.01, 0], "glucose": [134.0, -6.0, 0.35, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [17.0, -3.0, 0.25, 0]}}]}}
```

---
## Tình huống S11
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 1, "pull_body": true, "reasons": ["moving_axes:3", "borderline_probability", "high_flickering:13"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.276, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 1, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 1, "organ": 0, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "vital"}, "nets": [{"id": "vital", "k": 6, "code": "001000", "trigrams": [4, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3], "moving": [3, 4], "flips12": 13, "body": {"map": [96.0, -31.0, 0.0, 0], "sbp": [148.0, -48.0, 0.0, 0], "resp": [23.0, 1.0, 0.68, 1], "hr": [90.0, 0.0, 0.5, 0], "temp_dev": [-0.2, -0.8, 0.01, 0], "o2sat": [96.0, -4.0, 0.02, 0]}}, {"id": "organ", "k": 6, "code": "?00?00", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "moving": [5], "missing": [1, 4], "flips12": 1, "body": {"creat": [0.58, -0.62, 0.01, 0], "plt": [218.0, -68.0, 0.01, 0], "wbc_dev": [4.0, 0.0, 0.5, 0], "glucose": [116.0, -24.0, 0.08, 0]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [11.0, -9.0, 0.03, 0]}}]}}
```

---
## Tình huống S27
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 1, "pull_body": true, "reasons": ["moving_axes:1", "high_flickering:14"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.545, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 4, "n_obs": 11, "n_missing": 7, "nets_danger": {"vital": 2, "organ": 2, "gas": 0}, "nets_obs": {"vital": 6, "organ": 4, "gas": 1}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001010", "trigrams": [4, 2], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 5], "moving": [3], "flips12": 14, "body": {"map": [92.0, -27.0, 0.0, 0], "sbp": [122.0, -22.0, 0.0, 0], "resp": [23.0, 1.0, 0.68, 1], "hr": [76.0, -14.0, 0.01, 0], "temp_dev": [1.4, 0.4, 0.92, 1], "o2sat": [99.0, -7.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "?00?11", "trigrams": [null, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5, 6], "missing": [1, 4], "flips12": 1, "body": {"creat": [0.49, -0.71, 0.0, 0], "plt": [391.0, -241.0, 0.0, 0], "wbc_dev": [17.7, 13.7, 1.0, 1], "glucose": [155.0, 15.0, 0.82, 1]}}, {"id": "gas", "k": 6, "code": "?????0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 2, 3, 4, 5], "flips12": 0, "body": {"bun": [2.0, -18.0, 0.0, 0]}}]}}
```

---
## Tình huống S22
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 2, "pull_body": true, "reasons": ["moving_axes:2"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.925, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 6, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 2, "organ": 3, "gas": 1}, "nets_obs": {"vital": 6, "organ": 6, "gas": 2}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001100", "trigrams": [4, 1], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3, 4], "flips12": 3, "body": {"map": [88.0, -23.0, 0.0, 0], "sbp": [124.0, -24.0, 0.0, 0], "resp": [24.0, 2.0, 0.82, 1], "hr": [103.0, 13.0, 0.98, 1], "temp_dev": [0.6, -0.4, 0.08, 0], "o2sat": [96.0, -4.0, 0.02, 0]}}, {"id": "organ", "k": 6, "code": "011001", "trigrams": [6, 4], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 3, 6], "moving": [6], "flips12": 1, "body": {"lactate": [1.21, -0.79, 0.09, 0], "creat": [1.69, 0.49, 0.98, 1], "plt": [85.0, 65.0, 0.99, 1], "bili": [1.0, -0.2, 0.27, 0], "wbc_dev": [-0.3, -3.7, 0.0, 0], "glucose": [144.0, 4.0, 0.6, 1]}}, {"id": "gas", "k": 6, "code": "????01", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [6], "moving": [5], "missing": [1, 2, 3, 4], "flips12": 0, "body": {"fio2": [0.4, 0.0, 0.5, 0], "bun": [57.0, 37.0, 1.0, 1]}}]}}
```

---
## Tình huống S05
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 1, "pull_body": true, "reasons": ["moving_axes:2", "high_flickering:7"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.339, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 1, "n_danger": 7, "n_obs": 15, "n_missing": 3, "nets_danger": {"vital": 1, "organ": 4, "gas": 2}, "nets_obs": {"vital": 6, "organ": 5, "gas": 4}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "000010", "trigrams": [0, 2], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [5], "moving": [5], "flips12": 7, "body": {"map": [86.0, -21.0, 0.0, 0], "sbp": [121.5, -21.5, 0.0, 0], "resp": [16.5, -5.5, 0.02, 0], "hr": [72.5, -17.5, 0.01, 0], "temp_dev": [-1.05, 0.05, 0.57, 1], "o2sat": [100.0, -8.0, 0.0, 0]}}, {"id": "organ", "k": 6, "code": "?11110", "trigrams": [null, 3], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [2, 3, 4, 5], "moving": [6], "missing": [1], "flips12": 1, "body": {"creat": [1.81, 0.61, 0.99, 1], "plt": [47.0, 103.0, 1.0, 1], "bili": [1.5, 0.3, 0.82, 1], "wbc_dev": [9.1, 5.1, 1.0, 1], "glucose": [132.0, -8.0, 0.31, 0]}}, {"id": "gas", "k": 6, "code": "1??001", "trigrams": [null, 4], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "danger": [1, 6], "missing": [2, 3], "flips12": 0, "body": {"ph": [7.33, 0.02, 0.77, 1], "paco2": [42.0, -10.0, 0.0, 0], "fio2": [0.3, -0.1, 0.05, 0], "bun": [26.0, 6.0, 0.9, 1]}}]}}
```

---
## Tình huống S18
```json
{"handoff": {"from": "agent_a", "to": "llm_specialist", "route": "LLM_DEEP_INSPECT", "action_band": 2, "pull_body": true, "reasons": ["moving_axes:2", "high_flickering:7"]}, "payload": {"icsp": "0.6", "registry": "icu_sepsis@2", "reg_hash": "b476d1bbbc3b", "as_of": "T", "decision": {"p_event": 0.788, "p_source": "model:logreg_sepsis_bal", "p_calibrated": true, "base_rate_train": 0.0223, "action_band": 2, "n_danger": 2, "n_obs": 14, "n_missing": 4, "nets_danger": {"vital": 1, "organ": 1, "gas": 0}, "nets_obs": {"vital": 6, "organ": 5, "gas": 3}, "worst_net": "organ"}, "nets": [{"id": "vital", "k": 6, "code": "001000", "trigrams": [4, 0], "axes": ["map", "sbp", "resp", "hr", "temp_dev", "o2sat"], "danger": [3], "moving": [4], "flips12": 7, "body": {"map": [113.0, -48.0, 0.0, 0], "sbp": [156.0, -56.0, 0.0, 0], "resp": [24.0, 2.0, 0.82, 1], "hr": [89.0, -1.0, 0.43, 0], "temp_dev": [-0.6, -0.4, 0.08, 0], "o2sat": [94.0, -2.0, 0.12, 0]}}, {"id": "organ", "k": 6, "code": "000?10", "trigrams": [0, null], "axes": ["lactate", "creat", "plt", "bili", "wbc_dev", "glucose"], "danger": [5], "moving": [5], "missing": [4], "flips12": 1, "body": {"lactate": [1.1, -0.9, 0.06, 0], "creat": [0.41, -0.79, 0.0, 0], "plt": [406.0, -256.0, 0.0, 0], "wbc_dev": [4.2, 0.2, 0.57, 1], "glucose": [96.0, -44.0, 0.01, 0]}}, {"id": "gas", "k": 6, "code": "?0?0?0", "trigrams": [null, null], "axes": ["ph", "hco3", "be", "paco2", "fio2", "bun"], "missing": [1, 3, 5], "flips12": 0, "body": {"hco3": [27.6, -5.6, 0.0, 0], "paco2": [44.0, -12.0, 0.0, 0], "bun": [13.0, -7.0, 0.07, 0]}}]}}
```