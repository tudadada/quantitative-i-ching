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
