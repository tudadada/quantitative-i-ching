"""Live Space Weather & Geomagnetic Storm Radar (2026-11-26 NOAA SWPC + NASA OMNI Baseline)."""

import os
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from backtest_space_weather import DATA_DIR, FEAT_COLS, build_space_network, load_space_weather_snapshots
from core_bridge import MultiScaleFilter36


def run_live_space_radar() -> dict:
    snap = load_space_weather_snapshots(step_hours=12)
    X_all = snap[FEAT_COLS].values.astype(float)
    dX_all = np.zeros_like(X_all)
    dX_all[1:] = X_all[1:] - X_all[:-1]
    extra_cols = ["bz_south", "newell_proxy", "kp_chg6", "dst_chg6", "log_proton"]
    X_ml = snap[FEAT_COLS + extra_cols].values.astype(float)

    n = len(snap)
    net = build_space_network(X_all[max(0, n - 1461) : n - 1], dX_all[max(0, n - 1461) : n - 1], epochs=6)
    flt = MultiScaleFilter36(0.45, 0.05, n_subsystems=2)
    idx21 = list(range(0, 18)) + [42, 43, 44]
    v3_feat = np.zeros((n, 63))
    for t in range(n):
        xf, dxf = flt.step(X_all[t].reshape(2, 6), 1.0)
        sub_res, mac_res = net.infer_network(xf[:2], dxf[:2], top_k=1)
        v3_feat[t] = np.concatenate([
            sub_res[0][1].to_feature_vector()[idx21],
            sub_res[1][1].to_feature_vector()[idx21],
            mac_res.to_feature_vector()[idx21],
        ])

    # Load latest NOAA SWPC live readings (active satellite L1 + estimated Kp)
    mag = pd.read_csv(os.path.join(DATA_DIR, "noaa_live_mag.csv"))
    wind = pd.read_csv(os.path.join(DATA_DIR, "noaa_live_wind.csv"))
    kp_df = pd.read_csv(os.path.join(DATA_DIR, "noaa_live_kp.csv"))
    mag_act = mag[mag["active"] == True].dropna(subset=["bt", "bz_gsm"]).tail(360)
    wind_act = wind[wind["active"] == True].dropna(subset=["proton_speed", "proton_density"]).tail(360)
    kp_tail = kp_df.dropna(subset=["estimated_kp"]).tail(60)

    bz_now = float(mag_act["bz_gsm"].tail(60).mean())
    bz_min6 = float(mag_act["bz_gsm"].min())
    bt_now = float(mag_act["bt"].tail(60).mean())
    sig_b = float(mag_act["bz_gsm"].tail(60).std())
    sw_now = float(wind_act["proton_speed"].tail(60).mean())
    sw_chg6 = float(wind_act["proton_speed"].tail(60).mean() - wind_act["proton_speed"].head(60).mean())
    dens_now = float(wind_act["proton_density"].tail(60).mean())
    press_now = float(2.0e-6 * dens_now * (sw_now ** 2))
    kp_now = float(kp_tail["estimated_kp"].iloc[-1] * 10.0)
    kp_prev = float(kp_tail["estimated_kp"].iloc[0] * 10.0)
    dst_now = float(snap["c2_dst_now"].iloc[-1])  # fallback latest OMNI Dst
    f107_now = float(snap["c2_f107"].iloc[-1])
    e_now = float(-sw_now * bz_now * 1e-3)
    bz_s = max(-bz_now, 0.0)
    newell = float(sw_now * (max(bt_now, 0.1) ** 0.66) * bz_s)
    log_p = float(snap["log_proton"].iloc[-1])

    x_live_cube = np.array([
        [bz_now, bt_now, sw_now, press_now, sig_b, dens_now],
        [kp_now, dst_now, e_now, sw_chg6, bz_min6, f107_now],
    ], dtype=float)
    xf_l, dxf_l = flt.step(x_live_cube, 1.0)
    sub_l, mac_l = net.infer_network(xf_l[:2], dxf_l[:2], top_k=1)
    v3_live = np.concatenate([
        sub_l[0][1].to_feature_vector()[idx21],
        sub_l[1][1].to_feature_vector()[idx21],
        mac_l.to_feature_vector()[idx21],
    ]).reshape(1, -1)
    x_ml_live = np.array([[
        bz_now, bt_now, sw_now, press_now, sig_b, dens_now,
        kp_now, dst_now, e_now, sw_chg6, bz_min6, f107_now,
        bz_s, newell, kp_now - kp_prev, 0.0, log_p,
    ]], dtype=float)

    preds = {}
    for target, lag in [("y_g1_6h", 1), ("y_g1_24h", 2), ("y_g2_24h", 2)]:
        tr = np.arange(max(730, n - 6000), n - lag - 1)
        y_tr = snap[target].values[tr].astype(int)
        sc_l = StandardScaler()
        clf_l = LogisticRegression(C=0.1, max_iter=300).fit(sc_l.fit_transform(X_ml[tr]), y_tr)
        sc_v = StandardScaler()
        clf_v = LogisticRegression(C=0.1, max_iter=300).fit(sc_v.fit_transform(v3_feat[tr]), y_tr)
        gb = HistGradientBoostingClassifier(max_depth=3, max_iter=50, learning_rate=0.05, l2_regularization=10.0, random_state=42)
        gb.fit(np.hstack([v3_feat[tr], X_ml[tr]]), y_tr)

        pl = float(clf_l.predict_proba(sc_l.transform(x_ml_live))[0, 1])
        pv = float(clf_v.predict_proba(sc_v.transform(v3_live))[0, 1])
        pg = float(gb.predict_proba(np.hstack([v3_live, x_ml_live]))[0, 1])
        preds[target] = {"logit": pl, "v3_sup": pv, "histgb": pg, "hybrid": 0.45 * pv + 0.55 * pg}

    return {
        "live_time": str(kp_tail["time_tag"].iloc[-1]),
        "bz_gsm": bz_now,
        "bt": bt_now,
        "sw_speed": sw_now,
        "proton_dens": dens_now,
        "kp_now": kp_now / 10.0,
        "solar_wind_risk": float(sub_l[0][1].system_risk),
        "magneto_risk": float(sub_l[1][1].system_risk),
        "v3_risk": float(mac_l.system_risk),
        "v3_tension": float(mac_l.internal_tension),
        "preds": preds,
    }


def main() -> None:
    r = run_live_space_radar()
    print(f"=== LIVE SPACE WEATHER & GEOMAGNETIC RADAR ({r['live_time']} UTC) ===")
    print(f"  NOAA L1 Live: Speed={r['sw_speed']:.1f} km/s, |B|={r['bt']:.2f} nT, Bz_GSM={r['bz_gsm']:+.2f} nT, Dens={r['proton_dens']:.2f}/cm3, Kp={r['kp_now']:.1f}")
    print(f"  V3.0 Radar  : SolarWind={r['solar_wind_risk']*100:.1f}% | Magnetosphere={r['magneto_risk']*100:.1f}% | TotalRisk={r['v3_risk']*100:.1f}% | Tension={r['v3_tension']*100:.1f}%")
    for k, lbl in [("y_g1_6h", "Bão G1+ (Kp>=5) trong 6h tới "), ("y_g1_24h", "Bão G1+ (Kp>=5) trong 24h tới"), ("y_g2_24h", "Bão lớn G2+ (Kp>=6) trong 24h")]:
        p = r["preds"][k]
        print(f"  {lbl}: HistGB={p['histgb']*100:5.1f}% | Logit={p['logit']*100:5.1f}% | Hybrid(V3+GB)={p['hybrid']*100:5.1f}%")


if __name__ == "__main__":
    main()
