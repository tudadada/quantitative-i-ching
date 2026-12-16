"""CLI Runner for Economic & Financial Early-Warning Radar v3.0."""

import argparse
import os
from typing import Dict

from analog_matcher import find_macro_analogs, find_market_analogs
from economic_lexicon import classify_cross_horizon_regime
from macro_leading import inspect_latest_macro, load_macro_dataframe
from market_radar import inspect_latest_market, load_us_market_features, run_market_walk_forward


def format_markdown_report(
    mkt: Dict,
    mac: Dict,
    verdict: Dict[str, str],
    mkt_analogs: Dict,
    mac_analogs: Dict,
) -> str:
    lines = [
        f"# Economic & Financial Early-Warning Radar v3.0 — Báo cáo ngày {mkt['date']}",
        "",
        "## 1. Kết luận tổng hợp (Cross-Horizon Verdict)",
        f"- **Trạng thái:** {verdict['title']} (`{verdict['code']}`)",
        f"- **Diễn giải:** {verdict['summary']}",
        "",
        "## 2. Tầng 1 — Radar Thị trường Tài chính Mỹ (Hàng ngày, 4 cụm x 6 trục)",
        f"- **Ngày dữ liệu:** `{mkt['date']}` | **SPY:** `{mkt['spy']:.2f}` (60d DD `-{mkt['spy_dd60']*100:.2f}%`) | **VIX:** `{mkt['vix']:.2f}` | **10Y-3M:** `{mkt['curve_10y_3m']:+.2f}%`",
        f"- **Macro US Risk:** `{mkt['us_risk']*100:.1f}%` | **Internal Tension:** `{mkt['internal_tension']*100:.1f}%`",
        f"- **Nhãn Kinh tế:** {mkt['regime_econ']} *(Dịch: {mkt['regime_iching']} -> {mkt['forecast_iching']})*",
    ]
    for c in mkt["clusters"]:
        lines.append(f"  - `{c['name']}`: Risk = **{c['risk']*100:.1f}%** | Tension = `{c['tension']*100:.1f}%`")

    lines += [
        "",
        "## 3. Tầng 2 — Radar Kinh tế Thực Vĩ mô (FRED hàng tháng)",
        f"- **Tháng dữ liệu vĩ mô đầy đủ:** `{mac['month']}` (`USREC = {mac['usrec']:.0f}` -> {'Đang suy thoái' if mac['usrec'] > 0.5 else 'CHƯA suy thoái'})",
        f"- **Leading Macro Risk:** **`{mac['leading_risk']*100:.1f}%`** | **Tension:** `{mac['leading_tension']*100:.1f}%`",
        f"- **Thông số chính:** `T10Y2Y = {mac['t10y2y_latest']:+.2f}%` (ngày `{mac['t10y2y_latest_date']}`, TB tháng `{mac['t10y2y_month_avg']:+.2f}%`), `CPI YoY = {mac['cpi_yoy']:.2f}%`, `UNRATE = {mac['unrate']:.2f}%`, `INDPRO YoY = {mac['indpro_latest_yoy']:+.2f}%`, `FEDFUNDS = {mac['fedfunds']:.2f}%` (`FedTight12 = {mac['fed_tight12']:+.2f}%`), `BAA10YM = {mac['baa10ym']:.2f}%`",
        f"- **Cảnh báo hậu đảo ngược đường cong (18 tháng):** `{'BẬT' if mac['post_inversion_watch'] else 'TẮT'}` (đáy 18m = `{mac['curve_min_18m']:+.2f}%`)",
        "",
        "## 4. Tiền lệ lịch sử — Thị trường Tài chính (`2018–2026`)",
        f"- **Mẫu hình hiện tại:** {mkt_analogs['pattern_name']}",
    ]
    for ep in mkt_analogs["episodes"]:
        lines.append(
            f"  - `{ep['date']}` | SPY `{ep['spy']:.2f}`, VIX `{ep['vix']:.1f}`, Cred `{ep['cred_risk']*100:.1f}%` "
            f"-> 20d `{ep['ret_20']:+.2f}%`, 60d `{ep['ret_60']:+.2f}%`, 120d `{ep['ret_120']:+.2f}%` (MaxFurtherDD60d `{ep['min_dd_60']:+.2f}%`)"
        )
    if mkt_analogs["summary"]:
        lines.append("- **Tổng hợp xác suất sau điểm kích hoạt:**")
        for h, st in mkt_analogs["summary"].items():
            lines.append(
                f"  - Sau `{h}` (N={st['n']}): TB `{st['avg_ret']:+.2f}%`, Trung vị `{st['median_ret']:+.2f}%`, "
                f"Tỷ lệ tăng `{st['win_rate']:.1f}%`, Độ sụt thêm TB `{st['avg_max_further_dd']:+.2f}%`"
            )

    lines += [
        "",
        "## 5. Tiền lệ lịch sử — Kinh tế Vĩ mô (`1977–2025`)",
        f"- **Các đợt cùng cấu trúc (`USREC=0`, lạm phát cao, đường cong mỏng, tín dụng êm):** `{len(mac_analogs['rule_episodes'])}` đợt",
    ]
    for ep in mac_analogs["rule_episodes"]:
        rec_txt = f"Suy thoái sau {ep['months_to_rec']} tháng" if ep["rec_12m"] else f"Không suy thoái trong 12m (suy thoái kế tiếp sau {ep['months_to_rec']} tháng)" if ep["months_to_rec"] else "Không suy thoái"
        lines.append(
            f"  - `{ep['ym']}` | 10Y2Y `{ep['t10y2y']:+.2f}%`, CPI `{ep['cpi_yoy']:.2f}%`, UNRATE `{ep['unrate']:.1f}%` -> {rec_txt}"
        )

    lines += [
        "",
        "## 6. Ba đèn tín hiệu cần theo dõi",
        f"1. **Tín dụng (`Credit Risk`):** hiện `{mkt['clusters'][3]['risk']*100:.1f}%` (chú ý nếu vượt `55%` hoặc `BAA10YM > 2.0%`).",
        f"2. **Lạm phát (`CPI YoY`):** hiện `{mac['cpi_yoy']:.2f}%` (hạ về `~3%` là hạ cánh mềm; kẹt `>=4%` là rủi ro kiểu 1989/2007).",
        f"3. **Thất nghiệp (`UNRATE`):** hiện `{mac['unrate']:.2f}%` (chú ý nếu nhích lên vùng `4.5%–4.7%`).",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Economic & Financial Early-Warning Radar v3.0")
    parser.add_argument("--report", action="store_true", help="Write latest_report.md into economic_radar_v3/")
    args = parser.parse_args()

    f_mkt = load_us_market_features()
    mkt = inspect_latest_market(f_mkt)
    walk_df = run_market_walk_forward(f_mkt, refit_days=42, epochs=8)
    mkt_analogs = find_market_analogs(walk_df, f_mkt, mkt)

    m_df = load_macro_dataframe()
    mac = inspect_latest_macro()
    mac_analogs = find_macro_analogs(m_df, mac)

    verdict = classify_cross_horizon_regime(
        us_risk=mkt["us_risk"],
        credit_risk=mkt["clusters"][3]["risk"],
        rates_risk=mkt["clusters"][2]["risk"],
        leading_risk=mac["leading_risk"],
        cpi_yoy=mac["cpi_yoy"],
        unrate=mac["unrate"],
        post_inversion_watch=mac["post_inversion_watch"],
    )

    md = format_markdown_report(mkt, mac, verdict, mkt_analogs, mac_analogs)
    print(md)
    if args.report:
        out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "latest_report.md")
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(md)
        print(f"[Saved report] {out_path}")


if __name__ == "__main__":
    main()
