# Phạm vi, Điều kiện Áp dụng & Đánh giá Thực nghiệm — Fuzzy Hypercube V4.0

Tài liệu này tổng hợp **phạm vi áp dụng**, **điều kiện kỹ thuật**, **hướng dẫn cấu hình**, và **bằng chứng đối chứng thực nghiệm** của lõi `FuzzyHypercubeV4` + `HierarchicalNetworkV4` + `IncidentManagerV4` trong `fuzzy_hypercube_platform/`.

---

## 1. Những nâng cấp cốt lõi của V4.0 so với V3.0

1. **Định tâm ngưỡng thực tế (`center`, `scale_low`, `scale_high` trong `AxisConfigV4`):** Đặt điểm chuyển $\mu = 0.5$ đúng tại ngưỡng quyết định vật lý/lâm sàng (ví dụ `Lactate = 2.0`, `DO = 5.3`, `MAP = 68.0`) thay vì trung bình cộng `0.5 * (min + max)`.
2. **Tách bạch `CalibrationMode.FixedPhysical` và `CalibrationMode.AdaptiveBaseline`:** Ngăn tuyệt đối việc hiệu chuẩn trượt theo mùa làm biến dạng thước đo khi mục tiêu là ngưỡng vật lý cố định.
3. **Hiệu chuẩn bền vững `Median / MAD` (`calibrate_from_history` & `IncidentManagerV4`):** Loại bỏ vòng lặp ép về `target_calm = 0.12` và sàn ngưỡng nhạy `0.34` của V3.0; bổ sung chặn đuôi phân vị cho cửa sổ ngắn (`< 150` mẫu).
4. **Bất biến thứ tự trục (Order-Invariant Core):** Loại bỏ cơ chế nhân đôi ngầm định trục giữa `[1,2,3,2,3,4]` trong `mu_core`; thay bằng tổng hợp trọng số tường minh (`axis_weight`, `coherence`, `peak_delta`).
5. **Hỗ trợ dữ liệu thưa (`obs_mask_flat` & `recency`):** Theo dõi số bước trôi qua kể từ lần đo thật gần nhất (`recency = exp(-stale / tau)`) và giảm nhiễu `dx/dt` khi giá trị bị giữ phẳng qua `ffill`.
6. **Hai chế độ vector đặc trưng không đa cộng tuyến (`feature_mode`):**
   - `dense` (**16 chiều/đơn vị**: `mu(6) + delta(6) + 4 chỉ số tổng hợp`): tối ưu cho chuỗi thời gian dày, ít biến động missing (Kinh tế/Tài chính, Cảm biến liên tục ít mẫu).
   - `full` (**28 chiều/đơn vị**: thêm `tanh(signed_dev)` và `recency`): tối ưu cho dữ liệu có độ lệch cực đoan mạnh hoặc dữ liệu thưa có hành vi đo (`PhysioNet ICU`, `SKAB 5-Fold`).

---

## 2. Phạm vi áp dụng của V4.0 (Scope)

### A. Quy mô & Cấu trúc đầu vào
- **Số chiều:** Từ **1 đến 36 chỉ số số học liên tục**, gom vào **1 đến 6 phân hệ**, mỗi phân hệ **1 đến 6 trục** (không bị loãng điểm khi dùng ít hơn 6 trục/cụm).
- **Nếu hệ thống có > 36 chỉ số:** Cần gom/rút gọn trước hoặc tách thành nhiều phiên bản mạng theo từng khu vực/thiết bị.

### B. Vai trò kiến trúc (Nên đặt V4 ở đâu?)
1. **Động cơ giám sát độc lập ("Tiểu não định lượng" chạy Edge/CPU):**
   - Lọc nhiễu chuỗi thời gian, phát hiện chuyển pha sớm, chống bão cảnh báo (`IncidentManagerV4`), và chỉ mặt điểm tên cụm/trục gây rủi ro.
2. **Tầng tạo đặc trưng sạch cho Machine Learning (`Hybrid` với `HistGB` / `Ridge` / `Logistic`):**
   - Cung cấp không gian đặc trưng bị chặn $[0, 1]$ giúp chống sốc ngoại lệ và tăng hiệu năng tổng hợp.
3. **Tầng cảm biến định lượng đứng trước LLM / AI Agent (qua MCP/Tool):**
   - Nén hàng nghìn bản ghi thô thành gói trạng thái JSON gọn nhẹ, giảm chi phí token và ngăn LLM ảo giác số liệu khi phân tích nguyên nhân gốc hoặc gợi ý hành động.

### C. Những lĩnh vực ĐÃ KIỂM CHỨNG HIỆU QUẢ (và Ranh giới)
| Lĩnh vực | Bộ dữ liệu kiểm chứng | Kết quả nổi bật | Vai trò khuyên dùng của V4 |
| :--- | :--- | :--- | :--- |
| **Tài chính vĩ mô & Luân chuyển ETF** | `US Sector` (20 năm), `Global Macro` (19 năm) | `Pure_V4_Dense16d`: `+710.4%` (`US Sector`); `Pure_V4_Full`: `+319.4%` vs `V3 +148.7%` (`Global Macro`); `Meta5_V4_Full`: MaxDD `-24.1%` | **Lõi tạo tín hiệu chế độ + Van phòng thủ** (`AdaptiveBaseline` + `dense`) |
| **Bảo trì dự đoán Công nghiệp (IoT)** | `SKAB` (34 chuỗi bơm/van, `34,001` ticks) | `V4 Full (84d)`: AUC `0.8868` vượt `HistGB` (`0.8681`); `Hybrid`: `0.8842 / PR 0.8621`; `MAD Hysteresis` giảm `57.7%` báo động giả (`753.8 -> 319.0`) | **Lõi giám sát + Hybrid**; nếu *Few-Shot siêu ít (3 mẫu)* thì bản gọn `V3` (`0.8590`) vẫn nhỉnh hơn `V4` (`0.8197`), cả hai vượt xa `HistGB` (`0.7536`) |
| **Môi trường nước / Thủy sản** | `USGS Hackberry Bay` (`25,440` giờ, `2024–2026`) | `Pure Unsup V4`: PR-AUC tăng gấp đôi (`0.4262` vs `0.2133`); `V4 Sup`: AUC `0.9006` (nước an toàn `0.8536`, vượt `HistGB 0.8094`) | **`FixedPhysical` + `center`** đúng ngưỡng; nên ghép thêm biến đồng hồ ngày/đêm (`hod_sin/cos`) |
| **Hồ sơ ICU thưa (`EHR`)** | `PhysioNet 2019` (`1,500` ca, `58,275` giờ) | `V4` tăng `+52%..+72%` Utility so với `V3`, nhưng **`HistGB` thắng về Utility** (`+0.365` vs `+0.227`); `Hybrid` đạt `Pt-AUC 0.8028`, `Pt-PR 0.4720` | **Phụ trợ Hybrid cho `HistGB`**, không chạy độc lập thay EHR ML |

---

## 3. Điều kiện áp dụng chuẩn (Prerequisites & Guardrails)

### A. Điều kiện CẦN (Bắt buộc)
1. **Dữ liệu định lượng theo thứ tự thời gian:** Lấy mẫu tương đối đều hoặc truyền đúng `dt_sec` vào `step()`. Nếu có gián đoạn dài, truyền `obs_mask_flat=False` cho các kênh chưa đo mới.
2. **Mỗi trục xác định được cực tính thuộc 1 trong 3 dạng:** `OneSidedHigh`, `OneSidedLow`, hoặc `Symmetric`. Nếu biến có quan hệ đa đỉnh phức tạp, phải biến đổi về khoảng cách tới vùng chuẩn trước khi đưa vào trục.
3. **Không đưa nhiều trục trùng lặp tuyến tính (tương quan ~`0.99`) vào cùng một cụm** để tránh làm lệch trọng số cụm và chỉ số `coherence`.

### B. Điều kiện ĐỦ để tránh sai lầm cấu hình
1. **Chọn đúng `CalibrationMode`:**
   - Dùng **`FixedPhysical`** (cố định `center`, `scale_low`, `scale_high`) khi mục tiêu là **ngưỡng tuyệt đối** (`DO < 5.0 mg/L`, `Lactate > 2.0`, `Temp > 85°C`). *Tuyệt đối không dùng rolling recalibration qua các mùa.*
   - Dùng **`AdaptiveBaseline`** khi mục tiêu mang tính **tương đối theo chế độ hoặc theo từng máy riêng biệt** (vĩ mô tài chính, khởi động thiết bị mới).
2. **Chọn đúng `feature_mode`:**
   - Dùng **`dense` (`16` dims/đơn vị)** cho dữ liệu dày đều, ít mẫu huấn luyện, hoặc bài toán tài chính vĩ mô.
   - Dùng **`full` (`28` dims/đơn vị)** khi dữ liệu thưa/không đều cần tín hiệu `recency` và `signed_dev` hoặc có đủ tập mẫu vừa/lớn (như `SKAB 5-Fold`, `PhysioNet`).
3. **Cân chỉnh `min_high_floor` trong `IncidentManagerV4`:**
   - Mặc định `min_high_floor = 0.48` cắt rất tốt báo động giả (`FAR/1k` giảm hơn một nửa), nhưng nếu thiết bị có những lỗi âm ỉ biên độ nhỏ (như đóng van nhẹ ở `SKAB`), có thể hạ nhẹ xuống `0.40–0.44` tùy mức chịu đựng báo động giả của đội vận hành.

### C. Điều kiện LOẠI TRỪ (Không nên áp dụng V4 làm lõi chính)
- Dữ liệu phi cấu trúc (ảnh, âm thanh, văn bản thô) hoặc bài toán tĩnh không có chuỗi thời gian.
- Dữ liệu rất thưa (`>80% NaN`) mà tín hiệu chính nằm ở cờ hành vi đo, tuổi, hoặc biến phân loại phức tạp (nên dùng `HistGB`/`LightGBM` làm lõi chính).
- Giao dịch siêu ngắn hạn nơi biên lợi nhuận lý thuyết nhỏ hơn chi phí giao dịch/spread (`fx_usdjpy_v3`).
- Bài toán có bộ dữ liệu lớn sạch hàng trăm nghìn dòng theo quy luật vật lý tĩnh ổn định (`space_weather_v3`).
