# Global Multi-Asset Macro Rotation Lab v3.0

Phòng thí nghiệm kiểm chứng định lượng Walk-Forward (~19 năm dữ liệu thực `2007–2026`, trừ phí giao dịch `10 bps`) mở rộng trực tiếp từ `V3.0 FuzzyHypercubeEngine` & `Meta5` cho rổ **9 tài sản đa lớp toàn cầu**:
- Cổ phiếu vùng: `SPY` (Mỹ), `VGK` (Châu Âu), `EWJ` (Nhật Bản), `EEM` (Thị trường Mới nổi / Châu Á)
- Tài sản thực & Lạm phát: `GLD` (Vàng), `DBC` (Hàng hóa tổng hợp), `TIP` (Trái phiếu chống lạm phát thực)
- Trú ẩn & Tiền mặt: `TLT` (Trái phiếu Kho bạc Mỹ 20Y+), `SHY` (Trái phiếu ngắn hạn 1–3Y)

## Tệp chính
- `core_bridge.py`: Cầu nối tới `aiops_copilot_v3/core/engine_v3.py` (không sửa lõi gốc).
- `fetch_data.py`: Tải dữ liệu ETF từ Yahoo Finance và chuỗi vĩ mô FRED.
- `features.py`: Dựng 6 trục vĩ mô liên thị trường (`VIX`, `VIX Chg`, `10Y-2Y Curve`, `TIP/IEF Breakeven`, `DXY`, `Stock-Bond Corr 60d`) và đặc trưng tài sản hoàn toàn nhân quả.
- `tournament.py`: Giải đấu Walk-Forward so sánh `Global_Meta5_V3` với `Buy&Hold SPY`, `60/40`, `Equal-Weight`, `Mom60`, `SharpeMom`, `Logistic`, `HistGB`, `Pure V3`, và `Meta_NoV3_Ablation`.
- `run_daily_global_macro.py`: Tín hiệu phân bổ danh mục live hiện tại.
- `tests/test_global_macro.py`: Kiểm thử tự động.
