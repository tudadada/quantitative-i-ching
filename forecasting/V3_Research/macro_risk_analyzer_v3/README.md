# Macro Risk Analyzer V3.5 (Non-Diluting Cross-Country & Cross-Asset Regime Engine)

Nâng cấp kiến trúc từ đánh giá phản biện `Fuzzy_IChing_V5_Recession_EWS`, giữ nguyên hoàn toàn lõi `aiops_copilot_v3/core/engine_v3.py`.

## 5 điểm nâng cấp cốt lõi so với `economic_radar_v3/macro_leading.py`
1. **Bỏ ngưỡng cứng Mỹ hậu 1977:** Dùng 6 trục chuẩn hóa phổ quát nhân quả (`10Y-3M`, `Curve_Min18`, `Tight12`, `RealRate_Z`, `Infl_AbsShock`, `PostInv_Steepen`).
2. **Chống pha loãng tín hiệu (`Non-Diluting Envelope`):** Không cho phép các trục phụ đang yên làm suy yếu cảnh báo từ đường cong lợi suất (`v35_stress >= curve_sig`), đồng thời tách biệt thang đo stress và bộ phân loại **kiểu rủi ro vĩ mô** (`STAGFLATION_COST_SHOCK`, `CREDIT_LIQUIDITY_STRESS`, `MONETARY_TIGHTENING_PRESSURE`, `DEFLATIONARY_SLOWDOWN`, `CALM_EXPANSION`).
3. **Động lực học `Tension` & `Flips12`:** Theo dõi chập chờn chuyển trạng thái 12 tháng và xung đột nội tại.
4. **Luôn ghép đôi Số gốc + Nhãn V3.5 (`format_paired_diagnostic`):** Không bỏ thông tin mức tuyệt đối.
5. **Kiểm định chéo:** Ngoài mẫu Mỹ `1955–1977`, đa quốc gia OECD (`CA`, `GB`, `DE`), tách rủi ro tài sản (`SPY`, `TLT`, `GLD`, `DBC`, `SHY`), và đối chiếu vintage thực tế ALFRED.

## Cách chạy
```powershell
python evaluate_macro_analyzer.py
python run_latest_analysis.py
python tests/test_macro_risk_analyzer.py
```
