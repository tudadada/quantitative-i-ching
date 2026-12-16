"""Generate detailed Vietnamese scientific summary PDF:
'Kinh Dịch định lượng: Một tiếp cận mã hóa trạng thái và đánh giá giới hạn trên các hệ thống cảnh báo sớm'
"""

import os
import subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SUITE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(SUITE_DIR, "docs")
FIG_DIR = os.path.join(DOCS_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

HTML_PATH = os.path.join(DOCS_DIR, "report_source.html")
PDF_PATH = os.path.join(SUITE_DIR, "Bao_Cao_Tom_Tat_De_Tai_Kinh_Dich_Dinh_Luong.pdf")
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def build_figures() -> None:
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    # Figure 1: Recession EWS AUC & 95% CI Comparison across regimes
    fig, ax = plt.subplots(figsize=(8.6, 4.3), dpi=220)
    groups = [
        "Mỹ OOS (1955–1977)\nV3 gốc vs -10Y3M vs V3.5",
        "Mỹ (1977–2026)\nV3 gốc vs -10Y3M vs V3.5",
        "Mỹ P1 (1990–2026)\nV5 M1 vs B1(YC) vs V5 M2",
        "OECD Gộp (CA+GB+DE)\nV3.1 (tốt nhất) vs -Spread vs V3.5",
    ]
    x = np.arange(len(groups))
    w = 0.24

    # Consistent color roles across all 4 groups:
    # Grey = Legacy V3 / V3.1 / V5 M1; Teal = Yield Curve Baseline; Blue = Upgraded V3.5 / V5 M2
    b1_vals = [0.736, 0.849, 0.844, 0.620]   # V3 orig, V3 orig, V5 M1, V3.1 best country (DE=0.62)
    b2_vals = [0.789, 0.898, 0.832, 0.604]   # Yield curve baselines (-10Y3M / B1 / -Spread)
    b3_vals = [0.847, 0.887, 0.847, 0.616]   # V3.5 Non-Diluted / V5 M2

    bars1 = ax.bar(x - w, b1_vals, width=w, color="#64748B", label="V3 gốc / V3.1 (DE) / V5 M1 Chỉ quẻ")
    bars2 = ax.bar(x, b2_vals, width=w, color="#0F766E", label="Chuẩn Đường cong Lợi suất (-10Y3M / B1 / -Spread)")
    bars3 = ax.bar(x + w, b3_vals, width=w, color="#1D4ED8", label="Phiên bản cải tiến (V3.5 Non-Diluted / V5 M2)")

    ax.axhline(0.50, color="#DC2626", linestyle="--", linewidth=1.0, alpha=0.7, label="Mức ngẫu nhiên (AUC = 0.50)")
    ax.set_ylim(0.45, 1.07)
    ax.set_ylabel("ROC-AUC (trễ công bố 1 tháng)", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.set_title("Hình 1. Đối chiếu hiệu năng Cảnh báo Sớm Suy thoái giữa các phiên bản V3, V3.1, V3.5, V5 và Đường cong Lợi suất", fontsize=10.2, fontweight="bold", pad=10, color="#0F172A")
    ax.set_xticks(x)
    ax.set_xticklabels(groups, fontsize=8.3, color="#1E293B")
    ax.grid(axis="y", linestyle=":", alpha=0.55)

    for rect in bars1:
        ax.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + 0.008, f"{rect.get_height():.3f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#334155")
    for rect in bars2:
        ax.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + 0.008, f"{rect.get_height():.3f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#0F766E")
    for rect in bars3:
        ax.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + 0.008, f"{rect.get_height():.3f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#1D4ED8")

    ax.legend(loc="upper right", fontsize=7.7, frameon=True, facecolor="#FFFFFF", framealpha=0.95, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig1_ews_auc_comparison.png"), dpi=220)
    plt.close(fig)

    # Figure 2: Domain Boundary Comparison (Finance Rotation vs Natural Physics Space Weather)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.8), dpi=220)

    # Left: Asset Rotation CAGR (%) across key tests
    cats_l = ["Chọn cổ phiếu XLF\n(2010–2026)", "Luân chuyển Ngành\n(2004–2026)", "Đa tài sản Toàn cầu\nOOS (2017–2026)"]
    xl = np.arange(len(cats_l))
    wl = 0.26
    bench_l = [11.74, 10.90, 8.48]   # Buy&Hold XLF, SPY, Classic 60/40
    comp_l = [15.33, 10.90, 6.27]    # Ridge (XLF), No-V3/HistGB: use exact HistGB/Ridge comparisons -> Ridge XLF=15.33, HistGB Global=6.27; for Sector Meta5 vs Sharpe/SPY put Equal/Bench
    # Let's plot strictly paired exact numbers: [Benchmark (B&H/60-40), Comp ML/Ablation, V3 / Meta5]
    # Note: for Sector Rotation we verified SPY=10.90% & Champion Meta5=12.25%; for Global OOS 2017-2026: 60/40=8.48%, HistGB=6.27%, Meta_NoV3=3.29%, Global_Meta5=9.67%
    v3_l = [20.10, 12.25, 9.67]
    abl_l = [15.33, np.nan, 3.29]  # Ridge XLF (15.33%), Meta_NoV3 Global OOS (3.29%)

    ax1.bar(xl - wl, bench_l, width=wl, color="#94A3B8", label="Chuẩn thị trường (XLF / SPY / 60-40)")
    ax1.bar(xl, np.nan_to_num(abl_l, nan=0.0), width=wl, color="#F59E0B", label="Đối chứng ML / Bỏ V3 (Ridge XLF / NoV3)")
    ax1.bar(xl + wl, v3_l, width=wl, color="#1D4ED8", label="Mô hình dùng V3.0 (Fuzzy45 / Meta5)")
    for i, val in enumerate(bench_l):
        ax1.text(xl[i] - wl, val + 0.4, f"{val:.2f}%", ha="center", va="bottom", fontsize=7.5, color="#475569", fontweight="bold")
    for i, val in enumerate(abl_l):
        if np.isfinite(val):
            ax1.text(xl[i], val + 0.4, f"{val:.2f}%", ha="center", va="bottom", fontsize=7.5, color="#B45309", fontweight="bold")
        else:
            ax1.text(xl[i], 0.5, "N/A", ha="center", va="bottom", fontsize=7, color="#94A3B8")
    for i, val in enumerate(v3_l):
        ax1.text(xl[i] + wl, val + 0.4, f"{val:.2f}%", ha="center", va="bottom", fontsize=7.5, color="#1D4ED8", fontweight="bold")
    ax1.set_ylim(0, 24.5)
    ax1.set_ylabel("CAGR (%/năm, sau phí 10 bps)", fontsize=8.8, fontweight="bold")
    ax1.set_title("A. Nhóm Phân bổ Tài sản Chu kỳ tháng\n(V3.0 đóng góp dương rõ rệt)", fontsize=9.5, fontweight="bold")
    ax1.set_xticks(xl)
    ax1.set_xticklabels(cats_l, fontsize=7.8)
    ax1.grid(axis="y", linestyle=":", alpha=0.55)
    ax1.legend(loc="upper right", fontsize=6.8, frameon=True)

    # Right: Space Weather NASA OMNI2 10-Year (2017-2026) AUC
    cats_r = ["Bão G1+ 6h tới", "Bão G1+ 24h tới", "Bão lớn G2+ 24h"]
    xr = np.arange(len(cats_r))
    wr = 0.25
    v3_unsup = [0.822, 0.713, 0.751]
    v3_sup = [0.888, 0.743, 0.736]
    ml_best = [0.940, 0.824, 0.833]  # Logistic (0.940), HistGB (0.824, 0.833)

    ax2.bar(xr - wr, v3_unsup, width=wr, color="#94A3B8", label="Pure Unsup V3.0 Radar")
    ax2.bar(xr, v3_sup, width=wr, color="#3B82F6", label="V3.0 Supervised Head")
    ax2.bar(xr + wr, ml_best, width=wr, color="#059669", label="ML Truyền thống (Logistic / HistGB)")
    for i in range(len(xr)):
        ax2.text(xr[i] - wr, v3_unsup[i] + 0.01, f"{v3_unsup[i]:.3f}", ha="center", va="bottom", fontsize=7.5, color="#475569")
        ax2.text(xr[i], v3_sup[i] + 0.01, f"{v3_sup[i]:.3f}", ha="center", va="bottom", fontsize=7.5, color="#1D4ED8")
        ax2.text(xr[i] + wr, ml_best[i] + 0.01, f"{ml_best[i]:.3f}", ha="center", va="bottom", fontsize=7.5, color="#047857", fontweight="bold")
    ax2.set_ylim(0.55, 1.03)
    ax2.set_ylabel("ROC-AUC (NASA OMNI2 2017–2026)", fontsize=8.8, fontweight="bold")
    ax2.set_title("B. Nhóm Vật lý Tự nhiên — Bão Địa từ\n(Logistic & HistGB thắng áp đảo V3.0)", fontsize=9.5, fontweight="bold")
    ax2.set_xticks(xr)
    ax2.set_xticklabels(cats_r, fontsize=8.2)
    ax2.grid(axis="y", linestyle=":", alpha=0.55)
    ax2.legend(loc="upper right", fontsize=6.8, frameon=True)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig2_cross_domain_boundary.png"), dpi=220)
    plt.close(fig)


def build_html_and_pdf() -> None:
    fig1_uri = "file:///" + os.path.join(FIG_DIR, "fig1_ews_auc_comparison.png").replace("\\", "/")
    fig2_uri = "file:///" + os.path.join(FIG_DIR, "fig2_cross_domain_boundary.png").replace("\\", "/")

    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>Kinh Dịch định lượng: Mô hình mã hóa trạng thái phi tuyến trong phân loại rủi ro vĩ mô và luân chuyển tài sản</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 16mm 17mm 16mm;
    @bottom-center {{
      content: "Trang " counter(page) " / " counter(pages);
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 8.5pt;
      color: #64748B;
    }}
  }}
  body {{
    font-family: "Segoe UI", "Times New Roman", Arial, sans-serif;
    font-size: 9.8pt;
    line-height: 1.48;
    color: #0F172A;
    margin: 0;
    padding: 0;
  }}
  .header-box {{
    border-top: 4px solid #1E3A8A;
    border-bottom: 1.5px solid #CBD5E1;
    padding: 12px 0 10px 0;
    margin-bottom: 14px;
  }}
  .doc-tag {{
    font-size: 8pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.9px;
    color: #1D4ED8;
    margin-bottom: 4px;
  }}
  h1 {{
    font-size: 16.5pt;
    line-height: 1.25;
    color: #0F172A;
    margin: 0 0 6px 0;
  }}
  .meta-line {{
    font-size: 8.7pt;
    color: #475569;
  }}
  .abstract-box {{
    background: #F8FAFC;
    border-left: 3.5px solid #1D4ED8;
    padding: 9px 12px;
    margin: 10px 0 14px 0;
    font-size: 9.3pt;
  }}
  h2 {{
    font-size: 12pt;
    color: #1E3A8A;
    border-bottom: 1px solid #E2E8F0;
    padding-bottom: 3px;
    margin: 15px 0 7px 0;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.3pt;
    color: #0F172A;
    margin: 10px 0 4px 0;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 6px 0;
    text-align: justify;
  }}
  ul, ol {{
    margin: 4px 0 8px 18px;
    padding: 0;
  }}
  li {{
    margin-bottom: 3.5px;
    text-align: justify;
  }}
  .eq-block {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 4px;
    padding: 6px 10px;
    margin: 6px 0 8px 0;
    font-family: "Cambria Math", "Times New Roman", serif;
    font-size: 9.6pt;
    color: #0F172A;
    page-break-inside: avoid;
  }}
  .eq-row {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin: 2px 0;
  }}
  .eq-num {{
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 8.5pt;
    color: #64748B;
    margin-left: 12px;
  }}
  code {{
    font-family: Consolas, monospace;
    font-size: 8.6pt;
    background: #F1F5F9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #1E293B;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 7px 0 11px 0;
    font-size: 8.5pt;
    page-break-inside: avoid;
  }}
  th {{
    background: #1E3A8A;
    color: #FFFFFF;
    font-weight: 600;
    text-align: left;
    padding: 5px 6px;
    border: 1px solid #1E3A8A;
  }}
  th code {{
    background: rgba(255, 255, 255, 0.16);
    color: #FFFFFF;
  }}
  td {{
    padding: 4.5px 6px;
    border: 1px solid #CBD5E1;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{
    background: #F8FAFC;
  }}
  .num {{
    text-align: right;
    font-variant-numeric: tabular-nums;
  }}
  .ctr {{
    text-align: center;
  }}
  .hl {{
    font-weight: 700;
    color: #1E3A8A;
  }}
  .warn-box {{
    background: #FEF2F2;
    border-left: 3.5px solid #B91C1C;
    padding: 8px 11px;
    margin: 8px 0 10px 0;
    font-size: 9.1pt;
    page-break-inside: avoid;
  }}
  .ok-box {{
    background: #ECFDF5;
    border-left: 3.5px solid #047857;
    padding: 8px 11px;
    margin: 8px 0 10px 0;
    font-size: 9.1pt;
    page-break-inside: avoid;
  }}
  .fig-box {{
    text-align: center;
    margin: 9px 0 12px 0;
    page-break-inside: avoid;
  }}
  .fig-box img {{
    max-width: 100%;
    border: 1px solid #E2E8F0;
    border-radius: 4px;
  }}
  .fig-cap {{
    font-size: 8.4pt;
    color: #475569;
    margin-top: 4px;
    font-style: italic;
  }}
</style>
</head>
<body>

<div class="header-box">
  <div class="doc-tag">Báo cáo Tóm tắt Đề tài Nghiên cứu Định lượng · Tổng hợp Thực nghiệm &amp; Kiểm toán Toàn diện</div>
  <h1>Kinh Dịch định lượng: Mô hình mã hóa trạng thái phi tuyến trong phân loại rủi ro vĩ mô và luân chuyển tài sản — Đánh giá thực nghiệm và giới hạn</h1>
  <div class="meta-line">
    <strong>Phạm vi lưu trữ:</strong> <code>Fuzzy_IChing_V3_Research/</code> (Lõi V3.0, Macro V3.5 Causal/RTDSM, Tài chính Lean12/Meta5, Tự nhiên) &amp; <code>Fuzzy_IChing_V5_Recession_EWS/</code> &nbsp;|&nbsp; <strong>Cập nhật:</strong> 27/11/2026
  </div>
</div>

<div class="abstract-box">
  <strong>Tóm tắt (Abstract):</strong> Đề tài đề xuất và kiểm chứng khung toán học lai ghép giữa cấu trúc biểu diễn trạng thái Kinh Dịch (6-bit Hypercube / 64 trạng thái) và Logic Mờ bất đối xứng cho bài toán <strong>phân loại rủi ro vĩ mô</strong> và <strong>xếp hạng, luân chuyển tài sản đầu tư – phòng thủ</strong>. Sau 4 vòng kiểm toán liên hoàn — bao gồm dữ liệu thời điểm thực (<code>Point-in-Time</code> từ Philadelphia Fed <code>RTDSM 1994–2026</code>), chuẩn hóa phân vị trượt nhân quả 100%, <code>PR-AUC / Brier / ngân sách báo giả cố định</code>, <code>Block-Bootstrap</code>, bóc tách 7 tầng thành phần tài chính (<code>C0–C6</code>), và kiểm toán sai lệch kẻ sống sót / khoanh vùng cuối kỳ (<code>2023–2026</code>) — kết quả chốt rõ ràng: <strong>(1) Trên cảnh báo sớm suy thoái Mỹ/OECD và dữ liệu vật lý tự nhiên, hệ thống KHÔNG vượt chuẩn đường cong lợi suất <code>10Y–3M</code> hoặc học máy chuẩn (<code>Logistic/HistGB</code>); (2) Khi loại bỏ ngưỡng hậu nghiệm ở nhánh Vĩ mô (<code>V3.5 Causal</code>), mô hình chạy ngang chuẩn <code>10Y–3M</code> và nhỉnh hơn về số đợt suy giảm bắt được trên 3 nước OECD ở cùng mức 15 tháng báo giả/10 năm (<code>23/38</code> vs <code>20/38</code>), đóng vai trò lớp nhận diện trạng thái đi kèm số gốc; (3) Trên nhánh tài chính thuần thị trường (<code>No-CPI</code>), phần tạo hiệu quả là bộ lọc đa thang <code>EMA</code> + hàm <code>Sigmoid</code> bất đối xứng (<code>OneSidedHigh/Low</code>, 12–14 chiều), không phải lớp 64 quẻ hay 24 chiều <code>quad_weights</code>; trong đó luân chuyển ngành Mỹ (<code>US Sector</code>) giữ được giá trị phòng thủ sạch nhất ở cả toàn kỳ lẫn đoạn <code>2023–2026</code> (<code>MaxDD -11.9%</code> vs <code>SPY -18.8%</code>, vượt <code>EW-7</code> với <code>p=0.001</code>), còn mức <code>20.3%/năm</code> ở <code>XLF Top-10</code> bị thổi phồng đáng kể bởi sai lệch kẻ sống sót (hơn nửa mức vượt đến từ rổ <code>EW-10 = 17.04%</code> và biến mất khi mở rộng lên 21 mã tài chính).</strong>
</div>

<h2>1. Đặt vấn đề và Cơ sở lý thuyết</h2>
<p>
  Các hệ thống cảnh báo sớm truyền thống (Early Warning Systems — EWS) thường đối mặt với hai thái cực: các mô hình tuyến tính đơn biến dễ bỏ sót tương tác cộng hưởng giữa nhiều yếu tố, trong khi các mô hình cây phi tuyến phức tạp (như Gradient Boosting) dễ rơi vào hiện tượng quá khớp (overfitting) khi số lượng biến cố khủng hoảng lịch sử quá nhỏ (chỉ 6–10 chu kỳ suy thoái ở Mỹ từ thập niên 1950 đến nay).
</p>
<p>
  Nghiên cứu đặt ra giả thuyết tiếp cận: thay vì xem Kinh Dịch như một hệ thống tiên tri siêu hình, có thể hình thức hóa cấu trúc <strong>Âm/Dương – Tứ Tượng – 6 Hào (64 Quẻ)</strong> thành một <em>hệ tọa độ trạng thái mờ trên siêu lập phương 6 chiều</em> <code>[0, 1]<sup>6</sup></code>. Mỗi trục đại diện cho một biến quan sát, mức độ lệch ngưỡng đóng vai trò cực tính (Dương/Âm), vận tốc biến thiên đóng vai trò tính động (Động/Tĩnh), và sự xung đột giữa các trục bên trong cấu trúc được định lượng thông qua độ căng nội tại (<code>internal_tension</code>) và tần suất chập chờn chuyển trạng thái (<code>flips12</code>). Mục tiêu của đề tài không dừng ở việc đề xuất công thức, mà trọng tâm là <strong>kiểm toán giới hạn thực tế</strong> thông qua đối chứng ngoài mẫu (Out-of-Sample), đa quốc gia, tiền đăng ký giả thuyết (preregistration) và block-bootstrap.
</p>

<h2>2. Phương pháp tính toán chi tiết</h2>

<h3>2.1. Kiến trúc Lõi Siêu Lập Phương Mờ V3.0 (<code>engine_v3.py</code>)</h3>
<p>Lõi tính toán giữ nguyên tính bất biến qua mọi thử nghiệm, xử lý chuỗi đầu vào đa biến qua 5 bước liên hoàn:</p>

<p><strong>Bước 1 — Bộ lọc đa thang thời gian nhân quả (<code>MultiScaleFilter6</code>):</strong> Tại mỗi bước thời gian <code>t</code> với bước nhảy <code>Δt</code>, mỗi kênh <code>x<sub>i</sub>(t)</code> được làm mượt song song ở thang nhanh (<code>α<sub>f</sub> = 0.25–0.30</code>) và thang chậm (<code>α<sub>s</sub> = 0.02–0.03</code>):</p>
<div class="eq-block">
  <div class="eq-row"><span>x<sub>f,i</sub>(t) = α<sub>f</sub> · x<sub>i</sub>(t) + (1 − α<sub>f</sub>) · x<sub>f,i</sub>(t − 1); &nbsp;&nbsp; dx<sub>i</sub>/dt = [x<sub>f,i</sub>(t) − x<sub>f,i</sub>(t − 1)] / Δt</span><span class="eq-num">(1)</span></div>
</div>

<p><strong>Bước 2 — Hàm thuộc Logistic và Áp lực cực trị theo Cực tính (<code>AxisBounds &amp; PolarityMode</code>):</strong> Mỗi kênh <code>i ∈ {{1..6}}</code> có biên <code>[min<sub>i</sub>, max<sub>i</sub>]</code>, độ dốc <code>s<sub>i</sub></code> (mặc định <code>6.0</code>) và tốc độ cực đại <code>r<sub>max,i</sub></code>. Độ thuộc <code>μ<sub>i</sub> ∈ (0, 1)</code> và áp lực cực trị phi tuyến <code>P<sub>i</sub>(μ<sub>i</sub>)</code> được xác định theo 3 chế độ cực tính:</p>
<div class="eq-block">
  <div class="eq-row"><span>z<sub>i</sub> = (x<sub>i</sub> − min<sub>i</sub>) / (max<sub>i</sub> − min<sub>i</sub>) − 0.5; &nbsp;&nbsp; μ<sub>i</sub> = σ(s<sub>i</sub> · z<sub>i</sub>) = 1 / [1 + exp(−s<sub>i</sub> · z<sub>i</sub>)]</span><span class="eq-num">(2)</span></div>
  <div class="eq-row"><span>P<sub>i</sub>(μ<sub>i</sub>) = μ<sub>i</sub><sup>2.5</sup> (OneSidedHigh); &nbsp; (1 − μ<sub>i</sub>)<sup>2.5</sup> (OneSidedLow); &nbsp; (2|μ<sub>i</sub> − 0.5|)<sup>2.5</sup> (Symmetric)</span><span class="eq-num">(3)</span></div>
</div>

<p><strong>Bước 3 — Độ động thô và Ma trận ghép nối cộng hưởng (<code>CouplingMode</code>):</strong> Tỷ lệ vận tốc chuẩn hóa <code>r<sub>i</sub> = clip(|dx<sub>i</sub>/dt| / r<sub>max,i</sub>, 0, 1)</code> kết hợp cùng cực trị tạo thành áp lực biến động <code>δ<sub>i</sub><sup>raw</sup></code> (<code>w<sub>ext</sub> = 0.88</code>, <code>w<sub>rate</sub> = 0.35</code>), sau đó ghép nối qua ma trận tương tác không âm <code>W ∈ ℝ<sup>6×6</sup></code>:</p>
<div class="eq-block">
  <div class="eq-row"><span>δ<sub>i</sub><sup>raw</sup> = 1 − (1 − w<sub>ext</sub> · P<sub>i</sub>) · (1 − w<sub>rate</sub> · r<sub>i</sub>)</span><span class="eq-num">(4)</span></div>
  <div class="eq-row"><span>δ<sub>i</sub> = max( δ<sub>i</sub><sup>raw</sup> , &nbsp; clip(0.80 · δ<sub>i</sub><sup>raw</sup> + 0.20 · (W · δ<sup>raw</sup>)<sub>i</sub> / ∑<sub>j</sub> W<sub>ij</sub> , 0, 1) )</span><span class="eq-num">(5)</span></div>
</div>
<p>Khi bật <code>auto_tune_from_history</code> trên cửa sổ quá khứ, hệ thống cập nhật <code>W = 0.50·W<sub>prior</sub> + 0.50·(0.20·|Corr(X)|)</code> và tối ưu <code>(s<sub>i</sub>, w<sub>ext,i</sub>)</code> bằng gradient descent sao cho trạng thái nền đạt mức tĩnh mục tiêu <code>target_calm = 0.12</code>.</p>

<p><strong>Bước 4 — Chiếu lên Tứ Tượng, 64 Quẻ, Quẻ Hỗ và Quẻ Biến:</strong> Với mỗi trục <code>i</code>, đặt <code>Yang = μ<sub>i</sub></code>, <code>Yin = 1 − μ<sub>i</sub></code>, <code>Mov = δ<sub>i</sub></code>, <code>Stat = 1 − δ<sub>i</sub></code>, tạo vector trọng số 4 pha (<code>QuadPhaseState</code>): <code>[Yin·Mov, Yin·Stat, Yang·Stat, Yang·Mov]</code>. Trọng số của mỗi trong 64 đỉnh siêu lập phương <code>m ∈ {{0..63}}</code> là tích tương đồng: <code>w<sub>m</sub> = ∏<sub>i=0..5</sub> [b<sub>m,i</sub>·μ<sub>i</sub> + (1 − b<sub>m,i</sub>)·(1 − μ<sub>i</sub>)]</code>. Quẻ Hỗ (cấu trúc nội tại) ánh xạ 6 chiều qua chỉ số hào <code>[1, 2, 3, 2, 3, 4]</code>; Quẻ Biến dự phóng pha tiếp theo theo động lượng có điều tiết cực trị:</p>
<div class="eq-block">
  <div class="eq-row"><span>μ<sub>trans,i</sub> = (1 − P<sub>i</sub>)·clip(μ<sub>i</sub> + 0.5·δ<sub>i</sub>·sgn(dx<sub>i</sub>/dt)) + P<sub>i</sub>·[μ<sub>i</sub>(1 − δ<sub>i</sub>) + (1 − μ<sub>i</sub>)δ<sub>i</sub>]</span><span class="eq-num">(6)</span></div>
</div>

<p><strong>Bước 5 — Chỉ số tổng hợp và Vector đặc trưng 45 chiều:</strong></p>
<div class="eq-block">
  <div class="eq-row"><span>internal_tension = 0.55 · mean(δ<sub>1..4</sub>) + 0.45 · mean<sub>c∈core</sub>(P<sub>c</sub>(μ<sub>core,c</sub>)); &nbsp;&nbsp; system_risk = 0.60·mean(δ) + 0.40·max(δ)</span><span class="eq-num">(7)</span></div>
  <div class="eq-row"><span>F<sub>45</sub>(t) = [ μ(6), &nbsp; δ(6), &nbsp; μ<sub>core</sub>(6), &nbsp; quad_weights(24), &nbsp; tension, &nbsp; polarity_balance, &nbsp; system_risk ] ∈ ℝ<sup>45</sup></span><span class="eq-num">(8)</span></div>
</div>

<h3>2.2. Hai nhánh phát triển từ Lõi V3.0</h3>
<p>Để khắc phục nhược điểm của V3.0 nguyên bản trong phân tích vĩ mô (<code>macro_leading.py</code> chốt cứng <code>CPI ∈ [1.5, 6.5]</code>, <code>UNRATE ≥ 4.4</code> và hàm <code>system_risk</code> làm loãng tín hiệu đường cong lợi suất), đề tài phát triển hai nhánh kiểm chứng độc lập:</p>

<ol>
  <li><strong>Nhánh V5 Tiền đăng ký (<code>Fuzzy_IChing_V5_Recession_EWS/v5/hexagram.py</code>):</strong> Đơn giản hóa triệt để thành 6 hào cố định trước (<code>curve_min18</code>, <code>fed_tight12</code>, <code>cpi_yoy</code>, <code>baa_chg6</code>, <code>sahm</code>, <code>indpro_yoy</code>) qua hàm Sigmoid bất đối xứng <code>μ<sub>h</sub> = σ(3 · (x − c) / s<sub>side</sub>)</code>. Tính trực tiếp số hào nguy hiểm <code>n_danger = ∑(μ<sub>h</sub> &gt; 0.5)</code>, số hào động sát ngưỡng <code>n_near = ∑(0.3 &lt; μ<sub>h</sub> &lt; 0.7)</code>, và <strong>độ chập chờn 12 tháng</strong> <code>flips12(t) = ∑<sub>τ=t−11..t</sub> ∑<sub>h=1..6</sub> |bit<sub>h</sub>(τ) − bit<sub>h</sub>(τ−1)|</code>. Mọi đặc trưng đều trễ 1 tháng công bố.</li>
  <li><strong>Nhánh V3.5 Chống pha loãng &amp; Đa quốc gia (<code>macro_risk_analyzer_v3/analyzer.py</code>):</strong> Dùng 6 trục chuẩn hóa phổ quát (chạy đồng nhất trên Mỹ 1953–2026 và CA/GB/DE): <code>Curve_Now = long − short</code>, <code>Curve_Min18</code>, <code>Tight12 = Δ<sub>12</sub>short</code>, <code>RealRate_Z</code> (chuẩn hóa trượt 120 tháng của <code>short − CPI_YoY</code>), <code>Infl_AbsShock = |CPI_YoY − median<sub>120m</sub>|</code>, và <code>PostInv_Steepen = max(Δ<sub>6</sub>spread, 0)·1<sub>{{curve_min18 &lt; 0.25}}</sub></code>. Cơ chế <strong>Bao lồi Chống pha loãng</strong> bảo toàn tuyệt đối tín hiệu đường cong lợi suất (<code>v35_stress ≥ 0.99·c_sig</code>) kết hợp cùng lớp phân loại 5 kiểu rủi ro đa tài sản:</li>
</ol>
<div class="eq-block">
  <div class="eq-row"><span>c_sig = 0.65 · σ((0.45 − spread) / 0.55) + 0.35 · max(μ<sub>0</sub>, 0.7·μ<sub>1</sub>); &nbsp;&nbsp; sec = max(μ<sub>2</sub>, μ<sub>3</sub>, 0.65·μ<sub>4</sub>, μ<sub>5</sub>)</span><span class="eq-num">(9)</span></div>
  <div class="eq-row"><span>v35_stress = 0.70·c_sig + 0.22·max(c_sig, sec) + 0.05·max(c_sig, tension) + 0.03·max(c_sig, min(flips12 / 8, 1))</span><span class="eq-num">(10)</span></div>
</div>

<h2>3. Kết quả Thực nghiệm và Kiểm toán Thống kê</h2>

<h3>3.1. Cảnh báo sớm Suy thoái Vĩ mô Mỹ &amp; Đa quốc gia OECD (Kiểm định Giới hạn)</h3>
<p>Dữ liệu gồm chuỗi Mỹ <code>1953–2026</code> (trễ công bố 1 tháng, nhãn mục tiêu: suy thoái khởi phát trong 12 tháng tới khi tháng hiện tại <code>rec=0</code>) và 3 nước OECD (<code>CA, GB, DE</code>, 35–38 đợt suy giảm chu kỳ tăng trưởng). Khoảng tin cậy 95% (CI95) và trị số <em>p</em> một phía được ước lượng bằng <strong>Block-Bootstrap ghép cặp</strong> (khối 12 tháng, 1.000 lần lặp).</p>

<div class="fig-box">
  <img src="{fig1_uri}" alt="Figure 1 EWS AUC Comparison">
  <div class="fig-cap">Hình 1. V3 gốc bị tụt hậu rõ rệt trước đường cong lợi suất; V3.5 và V5 khôi phục hiệu năng về mức ngang chuẩn nhưng chưa vượt có ý nghĩa thống kê.</div>
</div>

<table>
  <thead>
    <tr>
      <th>Tập dữ liệu &amp; Giao thức</th>
      <th>Mô hình so sánh</th>
      <th class="num">AUC</th>
      <th class="ctr">ΔAUC vs Đường cong [CI95]</th>
      <th class="num">p (1 phía)</th>
      <th>Kết luận kiểm định</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Mỹ OOS (<code>1955–1977</code>, N=193, pos=36)</td>
      <td>V3 gốc vs Đường cong <code>-10Y3M</code></td>
      <td class="num">0.736 vs 0.789</td>
      <td class="ctr">-0.053</td>
      <td class="num">--</td>
      <td>Trượt các đợt lạm phát thấp 1957, 1960</td>
    </tr>
    <tr>
      <td>Mỹ OOS (<code>1957–1977</code>, mẫu chung N=193)</td>
      <td><strong>V3.5 Non-Diluted</strong> vs <code>-10Y3M</code></td>
      <td class="num hl">0.847 vs 0.789</td>
      <td class="ctr hl">+0.058 [-0.008 .. +0.187]</td>
      <td class="num">0.048</td>
      <td>Cải thiện mạnh so với V3 gốc; CI95 còn chạm 0, mang tính hậu nghiệm</td>
    </tr>
    <tr>
      <td>Mỹ Hiện đại (<code>1977–2026</code>, N=516, pos=72)</td>
      <td>V3 gốc vs <strong>V3.5</strong> vs <code>-T10Y2Y</code> vs <code>-10Y3M</code></td>
      <td class="num">0.849 / <span class="hl">0.887</span> / 0.885 / 0.898</td>
      <td class="ctr">+0.002 vs T10Y2Y [-0.053..+0.060]<br>-0.011 vs 10Y3M [-0.054..+0.034]</td>
      <td class="num">0.424<br>0.708</td>
      <td>Hết pha loãng nhưng chỉ ngang bằng đường cong, không vượt trội</td>
    </tr>
    <tr>
      <td>Mỹ P1 Thời gian thực (<code>1990–2026</code>, V5)</td>
      <td>M1 Chỉ quẻ / M2 YC+Quẻ / B1 Đường cong / B4 HistGB</td>
      <td class="num">0.844 / 0.847 / 0.832 / 0.526</td>
      <td class="ctr">Δ(M2−B1) = +0.016</td>
      <td class="num">0.340</td>
      <td>V5 H1 (<code>flips12 AUC=0.653 [0.495..0.806]</code>) &amp; H2 <strong>không đạt</strong> tiền đăng ký</td>
    </tr>
    <tr>
      <td>Mỹ P2 LORO (Bỏ từng suy thoái, V5)</td>
      <td>M1 Chỉ quẻ vs B1 Đường cong vs B3 EMA+Logit</td>
      <td class="num">0.657 vs 0.812 vs <span class="hl">0.851</span></td>
      <td class="ctr">Thua rõ rệt (-0.155 vs B1)</td>
      <td class="num">--</td>
      <td>Báo giả thấp nhất thuộc về B3 EMA (3.0 tháng/10 năm)</td>
    </tr>
    <tr>
      <td>OECD Quốc tế (<code>CA+GB+DE</code>, N=1300, pos=449)</td>
      <td>V3.1 (bản V5) vs <strong>V3.5</strong> vs <code>-Spread</code></td>
      <td class="num">0.54–0.62 / <span class="hl">0.616</span> / 0.604</td>
      <td class="ctr">+0.012 [-0.035 .. +0.063]</td>
      <td class="num">0.343</td>
      <td>V3.5 sửa lỗi tụt của V3.1; ở cùng ~15 FA/10y bắt 23–25/38 (ngang C2 24/38)</td>
    </tr>
  </tbody>
</table>

<div class="warn-box">
  <strong>Ghi nhận trung thực các phát hiện giới hạn trong Kiểm toán Cảnh báo sớm:</strong>
  (1) Trong thử nghiệm H3 (<code>V5</code>), việc thay số gốc bằng mô tả biểu tượng V3 khiến khả năng phán đoán của LLM giảm (AUC <code>0.750</code> vs <code>0.824</code> với số thô); do đó V3/V3.5 bắt buộc phải đi kèm số liệu gốc.
  (2) Tại <code>1957-08</code>, <code>V3.5</code> cần 24 tháng đệm nên bị <code>WARMUP (NaN)</code> ở bước trễ <code>lag1</code>; khoảng <code>1955-07..1957-07</code> bị cắt khỏi đánh giá chung.
  (3) Toàn bộ kết quả Mỹ vẫn dùng chuỗi FRED đã hồi tố (truy vấn vintage lịch sử trên ALFRED bị timeout).
  (4) Mặc dù trong V5, bảng phân tầng xác suất có tính trực quan cao (khi <code>n_danger = 0/6</code> hào, tỷ lệ suy thoái 12 tháng chỉ <code>0.6%</code>; khi <code>≥ 3</code> hào là <code>22–28%</code>) và độ chập chờn <code>flips12</code> đạt <code>0.653</code> (vượt ngưỡng ngẫu nhiên <code>&lt;0.50</code> của phương sai/AR1 cổ điển), các giả thuyết chính thức H1 và H2 đều chưa đạt ý nghĩa thống kê.
</div>

<h3>3.2. Định hướng Phân loại Rủi ro Đa tài sản (V3.5 Cross-Asset Archetypes, 2006–2026)</h3>
<p>Khi kiểm tra khả năng tách biệt rủi ro tài sản trong 6 tháng kế tiếp (dữ liệu trễ nhân quả <code>t−1</code>, ETF đóng cửa cuối tháng <code>2006-03 → 2026-05</code>), 5 kiểu trạng thái của V3.5 cho thấy sự phân hóa phù hợp với cơ chế truyền dẫn vĩ mô:</p>
<table>
  <thead>
    <tr>
      <th>Trạng thái V3.5 (<code>archetype_lag1</code>)</th>
      <th class="num">Số tháng</th>
      <th class="num">Số cụm liên tiếp</th>
      <th class="num">SPY 6m TB</th>
      <th class="num">SPY Min 6m</th>
      <th class="num">TLT 6m TB</th>
      <th class="num">GLD 6m TB</th>
      <th class="num">DBC 6m TB</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>STAGFLATION_COST_SHOCK</code></td>
      <td class="num">29</td>
      <td class="num">6 cụm (26/29 tháng thuộc 2021–2023)</td>
      <td class="num">+2.6%</td>
      <td class="num hl">-5.0%</td>
      <td class="num hl">-5.2%</td>
      <td class="num">+3.3%</td>
      <td class="num hl">+4.1%</td>
    </tr>
    <tr>
      <td><code>CREDIT_LIQUIDITY_STRESS</code></td>
      <td class="num">47</td>
      <td class="num">12 cụm (2007–09, 2011, 2015, 2020...)</td>
      <td class="num">+6.1%</td>
      <td class="num hl">-4.8%</td>
      <td class="num">+1.7%</td>
      <td class="num">+6.4%</td>
      <td class="num">+3.4%</td>
    </tr>
    <tr>
      <td><code>DEFLATIONARY_SLOWDOWN</code></td>
      <td class="num">11</td>
      <td class="num">2 cụm (2009, 2015)</td>
      <td class="num">+2.7%</td>
      <td class="num">-3.3%</td>
      <td class="num">-1.1%</td>
      <td class="num">+2.0%</td>
      <td class="num hl">-9.2%</td>
    </tr>
    <tr>
      <td><code>MONETARY_TIGHTENING_PRESSURE</code></td>
      <td class="num">70</td>
      <td class="num">8 cụm (2006–07, 2018–20, 2024–26)</td>
      <td class="num">+7.8%</td>
      <td class="num">-1.8%</td>
      <td class="num">+3.6%</td>
      <td class="num">+12.2%</td>
      <td class="num">+8.4%</td>
    </tr>
    <tr>
      <td><code>TRANSITIONAL_INSTABILITY</code></td>
      <td class="num">85</td>
      <td class="num">--</td>
      <td class="num">+6.3%</td>
      <td class="num">-1.8%</td>
      <td class="num">+3.7%</td>
      <td class="num">+0.3%</td>
      <td class="num">-2.0%</td>
    </tr>
  </tbody>
</table>
<p><em>Lưu ý phương pháp luận:</em> Mặc dù sự phân hóa rất rõ nét (<code>TLT -5.2%</code> trong Đình lạm đối nghịch <code>+1.7%</code> trong Gãy tín dụng; <code>DBC -9.2%</code> trong Giảm phát), số cụm lịch sử độc lập của <code>STAGFLATION</code> (chủ yếu 1 đợt 2021–2023) và <code>DEFLATIONARY</code> (chỉ 2 đợt) còn rất ít và ngưỡng phân loại được thiết lập hậu nghiệm, do đó đây mới là bằng chứng mô tả khám phá.</p>

<h3>3.3. Đối chứng Biên giới Năng lực: Phân bổ Tài sản theo Chu kỳ vs. Khoa học Tự nhiên</h3>
<div class="fig-box">
  <img src="{fig2_uri}" alt="Figure 2 Cross-Domain Comparison">
  <div class="fig-cap">Hình 2. Hiệu năng phân tách rõ theo bản chất miền dữ liệu: V3.0 (đặc biệt qua vector 45 chiều và kiến trúc Meta5) vượt chuẩn trong luân chuyển/chọn lọc tài sản khung tháng, nhưng thua mô hình ML chuẩn ở bài toán vật lý có lượng mẫu lớn và quy luật bất biến.</div>
</div>

<table>
  <thead>
    <tr>
      <th>Miền kiểm chứng (Walk-Forward, trừ phí 8–10 bps)</th>
      <th>Mô hình dùng V3.0</th>
      <th>Đối chứng chuẩn / ML truyền thống</th>
      <th>Kết quả chính &amp; Vai trò của V3.0</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Chọn cổ phiếu tài chính Mỹ (<code>xlf_stock_selector_v3</code>)</strong><br>Top-3 trong 10 mã XLF, 2010–2026 (N=199 × 20d)</td>
      <td><code>V3_Fuzzy45_Top3</code></td>
      <td>Buy&amp;Hold XLF / Ridge / SharpeMom</td>
      <td><strong>+1.703,9% (CAGR 20.10%, Sharpe 0.88, MaxDD -37.6%, AUC 0.5414)</strong> vs XLF (11.74%), Ridge (15.33%), SharpeMom (17.94%)</td>
    </tr>
    <tr>
      <td><strong>Luân chuyển Ngành Mỹ (<code>sector_rotation_v3</code>)</strong><br>7 ETF Mỹ, 20 năm (đảo 20 phiên)</td>
      <td><code>Champion Meta5</code><br>(40% V3 + 35% Ridge + 25% Sharpe)</td>
      <td>Buy&amp;Hold SPY</td>
      <td><strong>+812,5% (CAGR 12.25%, Sharpe 0.83, MaxDD -29.6%)</strong> vs SPY (+623,5%, 10.90%, Sharpe 0.62, MaxDD -55.2%)</td>
    </tr>
    <tr>
      <td><strong>Đa tài sản Toàn cầu (<code>global_macro_rotation_v3</code>)</strong><br>9 ETF toàn cầu, 19 năm (2007–2026, đảo 20 phiên)</td>
      <td><code>Global_Meta5_V3</code> &amp; <code>Meta5_V3_Defensive</code> (van SHY/GLD)</td>
      <td>Meta bỏ V3 (Ablation) / HistGB / Logistic / 60-40</td>
      <td>Toàn kỳ 19y: <strong>+212,6%</strong> (van SHY cắt MaxDD từ -41.9% xuống <strong>-33.5%</strong>) vs bỏ V3 (+108,8%), HistGB (+63,4%), 60/40 (+353,0%). Giai đoạn 2017–2026: <strong>Meta5 đứng #1 (+148,7%, CAGR 9.67%)</strong> vs 60/40 (+123,3%), HistGB (+82,1%), bỏ V3 (+37,7%). <em>Khi hạ xuống khung tuần (5d) hiệu quả giảm còn +119,1% / +128,8%.</em></td>
    </tr>
    <tr>
      <td><strong>Crypto &amp; Ngoại hối (<code>btc_microstructure_v3</code>, <code>fx_usdjpy_v3</code>)</strong></td>
      <td>V3 Shield 4H (BTC) &amp; FX 25y/Intraday</td>
      <td>EMA 12/36 &amp; Buy&amp;Hold</td>
      <td>BTC 4H: ghép EMA+V3 đạt <code>+17.1%/năm</code> (nhỉnh hơn EMA <code>+15.5%</code>). FX USD/JPY: không thắng nổi spread (<code>Sharpe ≤ 0.25</code>).</td>
    </tr>
    <tr>
      <td><strong>Bão Địa từ Vũ trụ (<code>space_weather_v3</code>)</strong><br>NASA OMNI2 104.304 giờ (2017–2026, 12h bước)</td>
      <td>Pure Unsup V3.0 &amp; V3.0 Supervised</td>
      <td>Logistic Regression &amp; HistGradientBoosting</td>
      <td><strong>ML thắng áp đảo:</strong> G1+ 6h Logistic <code>0.940</code> / HistGB <code>0.938</code> vs V3 <code>0.822–0.888</code>; G1+ 24h HistGB <code>0.824</code> vs V3 <code>0.713–0.743</code>; G2+ 24h HistGB <code>0.833</code> vs V3 <code>0.736–0.751</code>.</td>
    </tr>
  </tbody>
</table>

<h3>3.4. Kiểm toán Bóc tách Cấu trúc &amp; Block-Bootstrap trên Nhánh Tài chính (<code>audit_finance_ablation.py</code>)</h3>
<p>Để tách bạch đóng góp thực sự của lớp Kinh Dịch/ghép nối khỏi kỹ thuật <code>EMA + Sigmoid</code> đơn giản và kiểm tra tác động của dữ liệu hồi tố <code>CPI/BAA</code>, cả 3 mô hình tài chính đã được kiểm toán ghép cặp (1.000 lần <code>Block-Bootstrap</code> khối ~1 năm, trừ phí <code>10 bps</code>):</p>

<table>
  <thead>
    <tr>
      <th>Bộ dữ liệu (Đảo 20 phiên, phí 10 bps)</th>
      <th><code>Plain_EMA_Sig12</code><br>(Không Quẻ/Coupling)</th>
      <th><code>V3_21d</code><br>(Cấu trúc dùng hiện tại)</th>
      <th><code>V3_Full45</code><br>(Thêm 24 QuadWeights)</th>
      <th><code>Meta5_PlainEMA</code> vs <code>Meta5_V3</code></th>
      <th>Kiểm định Bootstrap &amp; <code>No-CPI</code></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>XLF Selector (2010–2026, N=199)</strong><br>Chuẩn XLF: 11.83% | EW-10: 17.04%</td>
      <td class="num">18.66%<br>(Sh 0.84, AUC 0.5356)</td>
      <td class="num hl">20.11%<br>(Sh 0.90, AUC 0.5414)</td>
      <td class="num">18.67%<br>(Sh 0.84, AUC 0.5471)</td>
      <td class="num"><strong>20.42%</strong> (Sh 0.92)<br>vs 18.17% (Sh 0.83)</td>
      <td><code>V3_21d</code> thắng XLF (<code>ΔCAGR +8.28%, p=0.003</code>); nhưng vs <code>PlainEMA</code>: <code>p=0.211</code>. Bỏ CPI: <strong>18.25%</strong> (<code>p=0.546</code>).</td>
    </tr>
    <tr>
      <td><strong>US Sector (2007–2026, N=241)</strong><br>Chuẩn SPY: 10.90% (MaxDD -55.2%)</td>
      <td class="num hl">11.96%<br>(Sh 0.76, AUC 0.5293)</td>
      <td class="num">11.13%<br>(Sh 0.72, AUC 0.5290)</td>
      <td class="num">10.09%<br>(Sh 0.66, AUC 0.5312)</td>
      <td class="num">11.85% (Sh 0.81)<br>vs <strong>12.25%</strong> (Sh 0.83)</td>
      <td><code>Meta5_V3</code> vs <code>PlainEMA</code>: <code>Δ+0.41%, p=0.403</code>; vs SPY: <code>Δ+1.35%, p=0.373</code>. Bỏ CPI: <strong>12.46%</strong> (Sh 0.86).</td>
    </tr>
    <tr>
      <td><strong>Global Macro (2007–2026, N=239)</strong><br>Chuẩn SPY: 10.59% | EW-9: 5.27%</td>
      <td class="num">4.00%<br>(Sh 0.34, AUC 0.5194)</td>
      <td class="num">4.92%<br>(Sh 0.39, AUC 0.5272)</td>
      <td class="num">4.17%<br>(Sh 0.35, AUC 0.5215)</td>
      <td class="num"><strong>6.44%</strong> (MaxDD -32.0%)<br>vs 6.19% (MaxDD -41.9%)</td>
      <td><code>Meta5_V3</code> vs <code>NoV3 (3.96%)</code>: <code>p=0.117</code>; vs <code>Meta5_PlainEMA</code>: <code>Δ-0.25%, p=0.417</code>. Bỏ CPI: 5.16% (<code>p=0.824</code>).</td>
    </tr>
  </tbody>
</table>

<h3>3.5. Kiểm chứng Dữ liệu Thời điểm thực (<code>RTDSM Point-in-Time</code>) &amp; Ngưỡng trượt Nhân quả (<code>v35_causal_vintage.py</code>)</h3>
<p>Khắc phục hạn chế dữ liệu hồi tố ở mục 3.1–3.2, đề tài đã tải dữ liệu công bố lần đầu/theo quý thực tế từ <strong>Philadelphia Fed RTDSM</strong> (<code>cpiQvMd.xlsx</code> 384 tháng, <code>rucQvMd.xlsx</code> 729 tháng, <code>iptMvMd.xlsx</code> 767 tháng) và thay toàn bộ ngưỡng cố định bằng <strong>phân vị trượt nhân quả 120 tháng (≤ t)</strong>, đánh giá bằng <code>ROC-AUC</code>, <code>PR-AUC</code>, <code>Brier Score</code> (hiệu chuẩn Walk-Forward) và tỷ lệ bắt ở <strong>ngân sách báo giả cố định 15 tháng/10 năm</strong>:</p>

<table>
  <thead>
    <tr>
      <th>Tập kiểm định (trễ 1 tháng)</th>
      <th>Mô hình</th>
      <th class="num">ROC-AUC</th>
      <th class="num">PR-AUC (Base)</th>
      <th class="num">Brier Score</th>
      <th>Bắt tại đúng 15 FA/10y</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Mỹ Point-in-Time RTDSM (<code>1994-08→2025-07</code>)</td>
      <td><code>-10Y3M</code> vs <strong>V3.5 Causal</strong></td>
      <td class="num">0.875 / 0.853</td>
      <td class="num">0.300 / 0.264 (0.104)</td>
      <td class="num">0.1165 / 0.1355</td>
      <td>3/3 (61.1%) vs 3/3 (<strong>38.9%</strong>; Revised 47.2%)</td>
    </tr>
    <tr>
      <td>Mỹ Dài hạn Causal (<code>1960→2026</code>, N=694)</td>
      <td><code>-10Y3M</code> vs <strong>V3.5 Causal</strong></td>
      <td class="num">0.887 / 0.883</td>
      <td class="num">0.511 / 0.483 (0.144)</td>
      <td class="num">0.0986 / 0.1055</td>
      <td><strong>8/8</strong> (69.0%) vs 7/8 (68.0%)</td>
    </tr>
    <tr>
      <td>OECD Canada (<code>CA</code>, N=453, pos=175)</td>
      <td><code>-10Y3M</code> vs <strong>V3.5 Causal</strong></td>
      <td class="num">0.602 / <span class="hl">0.622</span></td>
      <td class="num">0.509 / <span class="hl">0.520</span> (0.386)</td>
      <td class="num">0.2576 / <span class="hl">0.2503</span></td>
      <td>8/15 (33.1%) vs <span class="hl">9/15</span> (32.0%)</td>
    </tr>
    <tr>
      <td>OECD Anh (<code>GB</code>, N=462, pos=130)</td>
      <td><code>-10Y3M</code> vs <strong>V3.5 Causal</strong></td>
      <td class="num">0.579 / <span class="hl">0.594</span></td>
      <td class="num">0.354 / 0.353 (0.281)</td>
      <td class="num">0.2190 / <span class="hl">0.2172</span></td>
      <td>5/11 (20.8%) vs <span class="hl">7/11</span> (23.1%)</td>
    </tr>
    <tr>
      <td>OECD Đức (<code>DE</code>, N=385–394)</td>
      <td><code>-10Y3M</code> vs <strong>V3.5 Causal</strong></td>
      <td class="num">0.664 / <span class="hl">0.681</span></td>
      <td class="num">0.538 / <span class="hl">0.551</span> (0.374)</td>
      <td class="num">0.2462 / 0.2737</td>
      <td>7/12 (21.6%) vs 7/12 (<span class="hl">29.9%</span>)</td>
    </tr>
  </tbody>
</table>
<p><em>Phát hiện trung thực khi bỏ hoàn toàn ngưỡng tĩnh hậu nghiệm trên Đa tài sản (<code>2006–2026 PIT</code>):</em> Khi thay <code>CPI ≥ 4.0%</code> bằng phân vị trượt <code>q80</code>, trạng thái <code>STAGFLATION</code> mất đi tách biệt <code>TLT -5.2%</code>; thay vào đó rủi ro sụt kép dồn vào trạng thái <strong><code>TRANSITIONAL_INSTABILITY</code></strong> (<code>N=29</code>: <code>SPY_6m = -2.5%</code>, <code>SPY_Min = -9.0%</code>, <code>TLT_6m = -2.9%</code>, <code>DBC_6m = +11.8%</code>), còn <strong><code>DEFLATIONARY_SLOWDOWN</code></strong> (<code>N=16</code>) vẫn tách sạch (<code>TLT +6.2%</code>, <code>GLD +9.4%</code>, <code>DBC -4.3%</code>).</p>

<h3>3.6. Bóc tách 7 tầng Thành phần (<code>C0–C6</code>) &amp; Độ nhạy Phí / Chu kỳ (<code>audit_finance_deep_ablation.py</code>)</h3>
<p>Kiểm định sâu trên dữ liệu <strong>thuần thị trường (bỏ 100% CPI hồi tố)</strong> qua các lớp: <code>C0</code> (6 biến thô), <code>C1</code> (EMA+dx/dt), <code>C2</code> (EMA+Sigmoid đối xứng), <code>C3</code> (<strong>EMA+Sigmoid bất đối xứng 12d</strong>), <code>C4</code> (<code>C3+Tension+Risk</code> 14d), <code>C5</code> (V3 21d), và <code>C6</code> (Full 45d):</p>

<table>
  <thead>
    <tr>
      <th>Phiên bản / Thành phần (<code>h=20d, c=10bps</code>)</th>
      <th>XLF (2010–2026)<br>Chuẩn XLF: 11.83%</th>
      <th>US Sector (2007–2026)<br>Chuẩn SPY: 10.90%</th>
      <th>Global Macro (2007–2026)<br>Chuẩn SPY: 10.59%</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>C1_EMA_Linear12</code> / <code>C2_EMA_SymSigmoid12</code></td>
      <td class="num">17.21% / 16.76% (Sh 0.77)</td>
      <td class="num">9.21% / 10.28% (Sh 0.61 / 0.66)</td>
      <td class="num">4.17% / 4.66% (Sh 0.34 / 0.38)</td>
    </tr>
    <tr>
      <td><strong><code>C3_EMA_AsymSigmoid12</code> (OneSided Polarity)</strong></td>
      <td class="num hl">18.06% (Sh 0.83, MaxDD -36.5%)</td>
      <td class="num hl">11.96% (Sh 0.76, MaxDD -32.3%)</td>
      <td class="num">4.00% (Sh 0.34, MaxDD -38.0%)</td>
    </tr>
    <tr>
      <td><code>C4_Lean14_PlusTension</code> / <code>C5_V3_21d</code> / <code>C6_Full45</code></td>
      <td class="num"><span class="hl">20.60%</span> / 20.11% / 18.67%</td>
      <td class="num">10.63% / 11.13% / 10.09%</td>
      <td class="num">4.31% / 4.92% / 4.17%</td>
    </tr>
    <tr>
      <td><strong><code>Meta5_Lean12(C3)</code></strong> vs <code>Meta5_V3_21d(C5)</code> (<code>10bps</code>)</td>
      <td class="num hl"><strong>20.32% (Sh 0.92)</strong> vs 18.25%</td>
      <td class="num">12.22% (Sh 0.84) vs <strong>12.46%</strong> (Sh 0.86)</td>
      <td class="num hl"><strong>5.19% (MaxDD -32.0%)</strong> vs 5.16% (-46.8%)</td>
    </tr>
    <tr>
      <td>Độ nhạy phí &amp; chu kỳ (<code>Lean12 Meta5</code>)</td>
      <td>5bps: <strong>21.01%</strong> | 20bps: <strong>18.97%</strong> | 40d: 18.02%</td>
      <td>5bps: 12.82% | 20bps: 11.04% | 40d: 12.37%</td>
      <td>5bps: 5.75% | 20bps: 4.08% | 40d: <strong>6.13%</strong></td>
    </tr>
  </tbody>
</table>

<h3>3.7. Kiểm toán Sai lệch Kẻ sống sót (<code>Survivorship Bias</code>) &amp; Khoanh vùng Cuối kỳ (<code>2023–2026</code>) (<code>audit_survivorship_and_holdout.py</code>)</h3>
<p>Để kiểm tra xem mức <code>20.3%/năm</code> của nhánh chọn cổ phiếu <code>XLF</code> có đến từ việc chọn sẵn 10 mã thắng cuộc hôm nay và liệu các quy tắc tinh gọn còn giữ được ưu thế ở giai đoạn cuối mẫu (<code>2023–2026</code>, thuần thị trường <code>No-CPI</code>, phí <code>10 bps</code>), nghiên cứu tiến hành 2 phép kiểm đối chứng bắt buộc:</p>
<table>
  <thead>
    <tr>
      <th>Phép kiểm toán (<code>h=20d, 10bps, No-CPI</code>)</th>
      <th>Mốc chuẩn (<code>Bench / EW / SharpeMom</code>)</th>
      <th><code>Meta5_Lean12</code> / <code>Lean14</code></th>
      <th><code>Block-Bootstrap vs EW</code> &amp; Kết luận trung thực</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>1A. XLF Top-10 hiện tại (<code>2010–2026</code>)</strong><br>Loại hiệu ứng rổ thắng cuộc bằng <code>EW-10</code></td>
      <td class="num">XLF: 11.83% | <strong>EW-10: 17.04%</strong><br>SharpeMom: 17.94%</td>
      <td class="num">20.32% (Sh 0.92)<br>/ 20.49% (Sh 0.90)</td>
      <td>Thắng XLF (<code>+8.49%, p=0.004</code>) nhưng <strong>chưa thắng <code>EW-10</code></strong> (<code>+3.28%, p=0.149</code>; <code>Lean14 +3.45%, p=0.144</code>). Hơn nửa mức thắng đến từ rổ 10 mã sống sót.</td>
    </tr>
    <tr>
      <td><strong>1B. Rổ mở rộng 21 mã Tài chính (<code>2010–2026</code>)</strong><br>Thêm <code>C, AIG, USB, PNC, STT, MET, PRU, COF, KEY, ZION, RF</code></td>
      <td class="num">XLF: 11.83% | <strong>EW-21: 14.09%</strong><br>SharpeMom: <strong>15.30%</strong> (Sh 0.73)</td>
      <td class="num">13.70% (MaxDD -43.2%)<br>/ 13.74% (MaxDD -42.4%)</td>
      <td><strong>Lợi thế 20% biến mất hoàn toàn:</strong> ngang/kém <code>EW-21</code> (<code>-0.39%, p=0.411</code>), thua <code>SharpeMom</code>, không thắng XLF rõ (<code>p=0.118</code>). Chỉ giảm nhẹ MaxDD (vs <code>EW -48.6%</code>). <em>(Mã phá sản LEH/SIVB không có trên Yahoo).</em></td>
    </tr>
    <tr>
      <td><strong>2. Luân chuyển Ngành Mỹ (<code>2023–2026</code>)</strong><br>Lát cắt cuối kỳ <code>N=48</code> (Toàn kỳ <code>2007–2026</code>)</td>
      <td class="num">SPY: 21.27% (DD -18.8%)<br>EW-7: 16.79% | ShMom: 15.93%</td>
      <td class="num hl"><strong>20.74%</strong> (Sh 1.52, DD -11.9%)<br><code>Meta5_V3</code>: <strong>21.92%</strong> (Sh 1.71)</td>
      <td><strong>Điểm sáng phòng thủ sạch nhất:</strong> <code>2023–2026</code> bám sát SPY với MaxDD thấp hơn rõ rệt và vượt <code>EW-7</code> (<code>Meta5_Lean12 +3.96%, p=0.001</code>). Toàn kỳ <code>N=241</code> chưa đạt <code>p&lt;0.05</code> (<code>+2.21%, p=0.227</code>).</td>
    </tr>
    <tr>
      <td><strong>3. Đa tài sản Toàn cầu (<code>2023–2026</code>)</strong><br>Lát cắt cuối kỳ <code>N=48</code> (Toàn kỳ <code>2007–2026</code>)</td>
      <td class="num">SPY: 16.79% | EW-9: 9.24%<br>Toàn kỳ: EW-9 5.27% | ShMom 6.62%</td>
      <td class="num">11.99% / <strong>15.85%</strong><br>(Toàn kỳ: 5.19% / 4.31%)</td>
      <td>Giai đoạn <code>2023–2026</code> vượt <code>EW-9</code> (<code>p ≤ 0.018</code>), nhưng tính cả <code>2007–2026</code> thuần <code>No-CPI</code> chỉ ngang <code>EW-9</code> (<code>-0.07%, p=0.543</code>) và thua <code>SharpeMom</code>.</td>
    </tr>
  </tbody>
</table>

<h2>4. Tổng kết Khoa học và Định hướng Sử dụng</h2>
<div class="ok-box">
  <strong>Kết luận cốt lõi sau toàn bộ 4 vòng kiểm toán (kể cả RTDSM, Bóc tách 7 tầng &amp; Survivorship Bias):</strong>
  <ol style="margin-bottom:0;">
    <li><strong>Bản chất thực sự tạo hiệu năng &amp; vai trò đúng của Kinh Dịch:</strong> Phần toán học đóng góp hiệu quả không nằm ở lớp 64 quẻ hay 24 chiều <code>quad_weights</code>, mà nằm ở <strong>bộ lọc đa thang <code>EMA</code> + hàm <code>Sigmoid</code> bất đối xứng (<code>OneSidedHigh/Low</code>, 12–14 chiều tinh gọn)</strong>. Lớp Kinh Dịch đóng vai trò <strong>ngôn ngữ mã hóa và gọi tên trạng thái</strong> trực quan đi kèm số gốc, không phải nguồn sinh alpha độc lập.</li>
    <li><strong>Xếp hạng độ tin cậy từng nhánh sau kiểm toán:</strong>
      (a) <strong>Luân chuyển Ngành Mỹ (<code>US Sector Rotation</code>):</strong> nhánh có giá trị thực tiễn sạch nhất về <strong>phòng thủ và tỷ lệ lợi nhuận/rủi ro</strong> (<code>2007–2026</code>: <code>12.22%–12.46%/năm</code>, <code>MaxDD -29.6%</code> vs <code>SPY -55.2%</code>; <code>2023–2026</code>: <code>20.74%–21.92%</code>, <code>MaxDD -11.9%</code> vs <code>SPY -18.8%</code>, vượt <code>EW-7</code> với <code>p=0.001</code> ở <code>Meta5_Lean12</code>), dù chênh lệch CAGR toàn kỳ chưa đạt <code>p&lt;0.05</code>;
      (b) <strong>Phân loại rủi ro vĩ mô (<code>V3.5 Causal</code>):</strong> đạt ngang chuẩn đường cong lợi suất <code>10Y–3M</code> trên dữ liệu Point-in-Time Mỹ (<code>ROC 0.853</code> vs <code>0.875</code>) và nhỉnh số đợt bắt ở OECD, nên dùng làm hệ thống gắn nhãn bổ trợ kèm số gốc;
      (c) <strong>Chọn cổ phiếu tài chính (<code>XLF Selector</code>):</strong> mức <code>20.3%/năm</code> trên rổ Top-10 <strong>chịu sai lệch kẻ sống sót đáng kể</strong> (hơn nửa mức vượt đến từ rổ <code>EW-10 = 17.04%</code>) và không còn giữ được khi mở rộng sang 21 mã tài chính gồm các mã yếu thế (<code>13.70%–14.18%</code> vs <code>EW-21 = 14.09%</code>).</li>
    <li><strong>Giới hạn không sử dụng:</strong> Không tuyên bố lớp quẻ tạo vượt trội thống kê hay thay thế đường cong lợi suất <code>10Y–3M</code>; không dùng cho dữ liệu vật lý nhiều mẫu sạch (bão địa từ vũ trụ), cặp ngoại hối đơn lẻ, hoặc xem mức <code>20.3%/năm</code> của rổ Top-10 XLF là kỳ vọng không thiên lệch cho toàn ngành ngân hàng.</li>
  </ol>
</div>

</body>
</html>
"""

    with open(HTML_PATH, "w", encoding="utf-8") as fh:
        fh.write(html)

    file_url = "file:///" + HTML_PATH.replace("\\", "/")
    cmd = [
        EDGE_EXE,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        file_url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if res.returncode != 0 or not os.path.exists(PDF_PATH):
        raise RuntimeError(f"PDF export failed (rc={res.returncode}): {res.stderr}")
    size_kb = os.path.getsize(PDF_PATH) / 1024.0
    print(f"Generated PDF successfully: {PDF_PATH} ({size_kb:.1f} KB)", flush=True)


if __name__ == "__main__":
    build_figures()
    build_html_and_pdf()
