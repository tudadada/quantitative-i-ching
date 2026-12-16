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
