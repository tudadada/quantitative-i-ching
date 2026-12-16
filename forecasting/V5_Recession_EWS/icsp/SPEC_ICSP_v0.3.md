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
