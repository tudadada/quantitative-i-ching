# Fuzzy I-Ching V3.0 — Tổng hợp Thuật toán Lõi & Các Thử nghiệm Triển khai

Thư mục này gom toàn bộ lõi thuật toán **Fuzzy Hypercube + I-Ching V3.0**, các dự án triển khai kiểm chứng thực nghiệm trong hội thoại `26/11/2026`, cùng các nguyên mẫu nghiên cứu tiền nhiệm.

## 1. Lõi Thuật toán Gốc (Không sửa đổi)
- **`aiops_copilot_v3/`**: Gói gốc chứa thuật toán trung tâm [engine_v3.py](aiops_copilot_v3/core/engine_v3.py) và [lexicon.py](aiops_copilot_v3/core/lexicon.py). Mọi module bên dưới đều nhập lại nguyên bản từ đây qua `core_bridge.py`.

## 2. Nhóm Tài chính & Vĩ mô (Thế mạnh cốt lõi của V3.0)
- **`xlf_stock_selector_v3/`**: Chọn Top-3 trong 10 cổ phiếu tài chính đầu ngành Mỹ (`V3_Fuzzy45_Top3` đạt CAGR `20.10%`, Sharpe `0.88` giai đoạn `2010–2026`).
- **`sector_rotation_v3/`**: Luân chuyển 7 ETF ngành Mỹ (`Champion Meta5`: CAGR `12.25%`, Sharpe `0.83`, MaxDD `-29.6%` trong 20 năm).
- **`global_macro_rotation_v3/`**: Luân chuyển 9 ETF đa tài sản toàn cầu (`SPY, VGK, EWJ, EEM, GLD, DBC, TIP, TLT, SHY`), kèm van phòng thủ `SHY/GLD` (2017–2026: `+148.7%` bản thuần, `+134.0%` bản có van phòng thủ, cắt MaxDD còn `-33.5%` trên 19 năm).
- **`economic_radar_v3/`**: Radar cảnh báo sớm 2 tầng (sàn Mỹ hàng ngày + kinh tế thực FRED 1977–2026 + đối chiếu tiền lệ lịch sử).
- **`btc_microstructure_v3/`** & **`fx_usdjpy_v3/`**: Thử nghiệm mở rộng sang Crypto và Ngoại hối (Crypto 4H hợp làm lá chắn phụ; FX cặp đơn không thắng được chi phí spread).

## 3. Nhóm Khoa học Tự nhiên, Môi trường & Thể thao (Đối chứng biên giới năng lực)
- **`vn_air_weather_v3/`**: Khí tượng & chất lượng không khí Việt Nam.
- **`vn_flood_hydrology_v3/`**: Thủy văn & nguy cơ lũ/cạn sông ngòi.
- **`sports_radar_v3/`**: Dữ liệu thể thao chuyên nghiệp hàng ngày.
- **`space_weather_v3/`**: Bão địa từ & thời tiết vũ trụ NASA OMNI2 10 năm (`HistGB`/`Logistic` thắng do quy luật vật lý ổn định và nhiều mẫu sạch).

## 4. Nguyên mẫu Tiền nhiệm (`legacy_fuzzy_prototypes/`)
- Chứa các thử nghiệm ngày `04/11/2026`: `fuzzy-delphi-fhe/`, `fhe_fuzzy_engine/`, `fuzzy_agent/`, `fuzzy_agent_v2/`, cùng `demo_fhe_fuzzy_vs_nn.py`, `fhe_fuzzy_system.py`, `main_demo.py`, `test_fuzzy_system.py`, `fuzzy_agent_dashboard.html`, `FHE_FUZZY_RESEARCH_PAPER.md`.
