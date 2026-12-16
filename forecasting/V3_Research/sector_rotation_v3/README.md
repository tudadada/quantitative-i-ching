# US Sector Rotation Quantitative Lab v3.0

Phòng thí nghiệm kiểm chứng định lượng trên **~22 năm dữ liệu thực tế (`2004–2026`)** của 7 tài sản luân chuyển Mỹ (`XLK`, `XLE`, `XLF`, `XLU`, `XLI`, `GLD`, `TLT`) cùng `SPY`, `VIX`, `TNX`, `IRX`, `DXY` và biến vĩ mô FRED có độ trễ công bố.

## Nguyên tắc kiến trúc
* **Giữ nguyên thuật toán gốc:** Tái sử dụng trực tiếp [engine_v3.py](../aiops_copilot_v3/core/engine_v3.py) qua [core_bridge.py](core_bridge.py).
* **Kiểm chứng không nhìn trước tương lai (Strict Walk-Forward):** Toàn bộ chỉ báo, chuẩn hóa, mô hình xác suất v3.0 và ML đối chứng chỉ huấn luyện trên dữ liệu quá khứ đã đóng sổ (`<= t - horizon`), có trừ phí giao dịch `10 bps` mỗi lần đảo danh mục.

## Cách chạy
```powershell
python fetch_data.py
python tournament.py
python optimize_ablation.py
python champion_model.py
python tests/test_sector_rotation.py
```

## Mô hình vô địch (`champion_model.py`)
* **Công thức:** `0.40 * z(V3_Fuzzy45_Prob) + 0.35 * z(Ridge_MultiFactor) + 0.25 * z(SharpeBlend)`, chọn **Top-3** theo tỷ trọng nghịch đảo biến động (`1 / Vol20`), đảo danh mục mỗi `20` phiên giao dịch (trừ phí `10 bps`).

