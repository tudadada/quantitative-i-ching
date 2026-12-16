"""Live Daily River Hydrology & Flood/Drought Radar for Red River & Mekong."""

import os
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from backtest_hydrology import FEAT_COLS, build_hydro_network, load_basin_features
from core_bridge import MultiScaleFilter36


def run_basin_live(basin_key: str, basin_name: str) -> dict:
    df, q85_base, q20_base = load_basin_features(basin_key)
    X_all = df[FEAT_COLS].values.astype(float)
    dX_all = np.zeros_like(X_all)
    dX_all[1:] = X_all[1:] - X_all[:-1]
    extra_cols = ["doy_sin", "doy_cos", "temp_mean", "wind_max", "up_rain1"]
    X_ml = df[FEAT_COLS + extra_cols].values.astype(float)

    n = len(df)
    net = build_hydro_network(X_all[max(0, n - 731) : n - 1], dX_all[max(0, n - 731) : n - 1], epochs=10)
    flt = MultiScaleFilter36(0.35, 0.04, n_subsystems=2)
    idx21 = list(range(0, 18)) + [42, 43, 44]
    v3_feat = np.zeros((n, 63))
    last_sub = last_mac = None
    for t in range(n):
        xf, dxf = flt.step(X_all[t].reshape(2, 6), 1.0)
        sub_res, mac_res = net.infer_network(xf[:2], dxf[:2], top_k=1)
        v3_feat[t] = np.concatenate([
            sub_res[0][1].to_feature_vector()[idx21],
            sub_res[1][1].to_feature_vector()[idx21],
            mac_res.to_feature_vector()[idx21],
        ])
        last_sub, last_mac = sub_res, mac_res

    preds = {}
    for target, lag in [("y_flood3", 3), ("y_surge20", 3), ("y_drought7", 7)]:
        tr = np.arange(365, n - lag - 2)
        y_tr = df[target].values[tr].astype(int)
        sc_l = StandardScaler()
        clf_l = LogisticRegression(C=0.1, max_iter=300).fit(sc_l.fit_transform(X_ml[tr]), y_tr)
        sc_v = StandardScaler()
        clf_v = LogisticRegression(C=0.1, max_iter=300).fit(sc_v.fit_transform(v3_feat[tr]), y_tr)
        gb = HistGradientBoostingClassifier(max_depth=3, max_iter=50, learning_rate=0.05, l2_regularization=5.0, random_state=42)
        gb.fit(np.hstack([v3_feat[tr], X_ml[tr]]), y_tr)

        p_l = float(clf_l.predict_proba(sc_l.transform(X_ml[-1:]))[0, 1])
        p_v = float(clf_v.predict_proba(sc_v.transform(v3_feat[-1:]))[0, 1])
        p_g = float(gb.predict_proba(np.hstack([v3_feat[-1:], X_ml[-1:]]))[0, 1])
        preds[target] = {"logit": p_l, "v3_sup": p_v, "histgb": p_g, "hybrid": 0.45 * p_v + 0.55 * p_g}

    last = df.iloc[-1]
    return {
        "basin": basin_name,
        "date": str(last["time"]),
        "q_down": float(last["c1_q_down"]),
        "q_up": float(last["c1_q_up"]),
        "q_down_chg3": float(last["c1_q_down_chg3"]),
        "up_down_gap": float(last["c1_up_down_gap"]),
        "rain_up7": float(last["c2_rain_up7"]),
        "rain_down3": float(last["c2_rain_down3"]),
        "q85_base": q85_base,
        "q20_base": q20_base,
        "flow_risk": float(last_sub[0][1].system_risk),
        "rain_risk": float(last_sub[1][1].system_risk),
        "v3_risk": float(last_mac.system_risk),
        "v3_tension": float(last_mac.internal_tension),
        "preds": preds,
    }


def main() -> None:
    print("=== LIVE RADAR THỦY VĂN SÔNG HỒNG & SÔNG MÊ KÔNG (2026-11-26) ===")
    for key, name in [("red_river", "Sông Hồng (Lào Cai -> Hà Nội)"), ("mekong", "Sông Mê Kông (Kratie -> Cần Thơ ĐBSCL)")]:
        r = run_basin_live(key, name)
        print(f"\n[{r['basin']}] Ngày: {r['date']} (Ngưỡng Lũ Q85={r['q85_base']:.0f}, Ngưỡng Cạn Q20={r['q20_base']:.0f} m3/s)")
        print(f"  Hiện tại: Q_hạ_lưu={r['q_down']:.1f} m3/s (3d {r['q_down_chg3']:+.1f}%), Q_thượng_nguồn={r['q_up']:.1f} m3/s, Chênh pha={r['up_down_gap']:+.1f}%, Mưa thượng nguồn 7d={r['rain_up7']:.1f}mm")
        print(f"  Radar V3.0: Dòng chảy={r['flow_risk']*100:.1f}% | Mưa/Bốc hơi={r['rain_risk']*100:.1f}% | Tổng Risk={r['v3_risk']*100:.1f}% | Tension={r['v3_tension']*100:.1f}%")
        pf, ps, pd_ = r["preds"]["y_flood3"], r["preds"]["y_surge20"], r["preds"]["y_drought7"]
        print(f"  Dự báo 1-3d Vượt ngưỡng lũ (Q85) : Logit={pf['logit']*100:5.1f}% | Hybrid={pf['hybrid']*100:5.1f}%")
        print(f"  Dự báo 1-3d Sóng tăng sốc (+20%+)  : Logit={ps['logit']*100:5.1f}% | HistGB={ps['histgb']*100:5.1f}% | Hybrid={ps['hybrid']*100:5.1f}%")
        print(f"  Dự báo 1-7d Cạn kiệt / Mặn (<=Q20) : Logit={pd_['logit']*100:5.1f}% | Hybrid={pd_['hybrid']*100:5.1f}%")


if __name__ == "__main__":
    main()
