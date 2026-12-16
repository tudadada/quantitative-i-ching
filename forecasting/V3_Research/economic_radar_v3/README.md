# Economic & Financial Early-Warning Radar v3.0

Gói triển khai chuyên biệt cho bài toán **Kinh tế vĩ mô & Thị trường tài chính Mỹ** (không bao gồm Crypto hay AIOps), tái sử dụng **nguyên bản thuật toán gốc** từ `../aiops_copilot_v3/core/engine_v3.py` qua [core_bridge.py](core_bridge.py).

## Nguyên tắc kiến trúc
* **Giữ nguyên thuật toán gốc:** Không sửa đổi hay sao chép đè lên [engine_v3.py](../aiops_copilot_v3/core/engine_v3.py).
* **Mỗi lĩnh vực là một gói file mới riêng:**
  * [economic_lexicon.py](economic_lexicon.py): Bộ giải nghĩa kinh tế dễ hiểu (`EconomicLexicon`) & Ma trận quyết định 2 tầng (`classify_cross_horizon_regime`).
  * [market_radar.py](market_radar.py): Radar Thị trường Tài chính Mỹ hàng ngày (4 cụm × 6 trục = 24 chỉ báo: Equity, Volatility, Rates/USD, Credit/Safe-Haven).
  * [macro_leading.py](macro_leading.py): Động cơ dự báo sớm Kinh tế thực (FRED hàng tháng: `T10Y2Y`, `FEDFUNDS`, `CPIAUCSL`, `BAA10YM`, `UNRATE`, `INDPRO`, `USREC`) + cờ cảnh báo hậu đảo ngược đường cong 18 tháng.
  * [analog_matcher.py](analog_matcher.py): Bộ tìm kiếm tiền lệ lịch sử & tính xác suất diễn biến sau đó.
  * [run_radar.py](run_radar.py): Chạy toàn bộ hệ thống và xuất báo cáo Markdown ([latest_report.md](latest_report.md)).

## Cách chạy nhanh
```powershell
python run_radar.py --report
python tests/test_economic_radar.py
```
