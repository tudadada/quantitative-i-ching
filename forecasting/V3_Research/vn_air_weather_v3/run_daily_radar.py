"""Live Daily Air-Quality & Weather Radar Runner for Hanoi & HCMC (24h-72h)."""

import os
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from backtest_air_weather import C1_SPECS, C2_SPECS, DATA_DIR, FEAT_COLS, build_air_network
from core_bridge import MultiScaleFilter36


def run_city_live(city_key: str, city_name: str, pm_thr: float, obs_cutoff: str = "2026-11-26T18:00") -> dict:
    full = pd.read_csv(os.path.join(DATA_DIR, f"{city_key}_hourly_full.csv"))
    obs = full[full["time"] <= obs_cutoff].dropna(subset=["pm2_5", "temperature_2m", "wind_speed_10m"]).reset_index(drop=True)
    fut = full[full["time"] > obs_cutoff].reset_index(drop=True)

    # Build causal hourly features up to latest observation hour
    obs["c1_pm25"] = obs["pm2_5"]
    obs["c1_pm25_24m"] = obs["pm2_5"].rolling(24).mean()
    obs["c1_pm25_chg24"] = obs["pm2_5"] - obs["pm2_5"].shift(24)
    obs["c1_no2"] = obs["nitrogen_dioxide"].rolling(6).mean()
    obs["c1_co"] = obs["carbon_monoxide"].rolling(6).mean()
    obs["c1_pm10_ratio"] = obs["pm10"] / np.maximum(obs["pm2_5"], 1.0)

    obs["c2_wind10"] = obs["wind_speed_10m"].rolling(6).mean()
    obs["c2_wind_shear"] = (obs["wind_speed_100m"] - obs["wind_speed_10m"]).rolling(6).mean()
    obs["c2_dew_spread"] = (obs["temperature_2m"] - obs["dew_point_2m"]).rolling(6).mean()
    obs["c2_press_chg24"] = obs["surface_pressure"] - obs["surface_pressure"].shift(24)
    obs["c2_rain24"] = obs["precipitation"].rolling(24).sum()
    obs["c2_vpd"] = obs["vapour_pressure_deficit"].rolling(6).mean()

    dt = pd.to_datetime(obs["time"])
    doy = dt.dt.dayofyear.values
    obs["doy_sin"] = np.sin(2.0 * np.pi * doy / 365.25)
    obs["doy_cos"] = np.cos(2.0 * np.pi * doy / 365.25)
    obs["temp_24m"] = obs["temperature_2m"].rolling(24).mean()
    obs["rh_24m"] = obs["relative_humidity_2m"].rolling(24).mean()
    obs["cloud_6m"] = obs["cloud_cover"].rolling(6).mean()
    obs["press_lvl"] = obs["surface_pressure"]

    pm_s = obs["pm2_5"].values
    rain_s = obs["precipitation"].values
    n = len(obs)
    fwd_pm_24 = np.full(n, np.nan)
    fwd_pm_72max = np.full(n, np.nan)
    fwd_rain_24 = np.full(n, np.nan)
    for i in range(n - 72):
        fwd_pm_24[i] = float(np.mean(pm_s[i + 1 : i + 25]))
        fwd_pm_72max[i] = float(np.max([np.mean(pm_s[i + 1 : i + 25]), np.mean(pm_s[i + 25 : i + 49]), np.mean(pm_s[i + 49 : i + 73])]))
        fwd_rain_24[i] = float(np.sum(rain_s[i + 1 : i + 25]))

    obs["y_pm24"] = (fwd_pm_24 >= pm_thr).astype(float)
    obs["y_pm72"] = (fwd_pm_72max >= pm_thr).astype(float)
    obs["y_rain24"] = (fwd_rain_24 >= 5.0).astype(float)

    extra_cols = ["doy_sin", "doy_cos", "temp_24m", "rh_24m", "cloud_6m", "press_lvl"]
    # Sample at the same hour of day as obs_cutoff (e.g., 18:00) for consistent diurnal training + live inference!
    hour_tag = obs_cutoff[-5:]
    snap = obs[obs["time"].str.endswith(hour_tag)].dropna(subset=FEAT_COLS + ["temp_24m"]).reset_index(drop=True)

    X_all = snap[FEAT_COLS].values.astype(float)
    dX_all = np.zeros_like(X_all)
    dX_all[1:] = X_all[1:] - X_all[:-1]
    X_ml_raw = snap[FEAT_COLS + extra_cols].values.astype(float)

    # Calibrate V3.0 on trailing 365 days and extract live state
    ns = len(snap)
    net = build_air_network(X_all[max(0, ns - 366) : ns - 1], dX_all[max(0, ns - 366) : ns - 1], epochs=10)
    flt = MultiScaleFilter36(0.35, 0.04, n_subsystems=2)
    idx21 = list(range(0, 18)) + [42, 43, 44]
    v3_feat = np.zeros((ns, 63))
    last_sub = last_mac = None
    for t in range(ns):
        xf, dxf = flt.step(X_all[t].reshape(2, 6), 1.0)
        sub_res, mac_res = net.infer_network(xf[:2], dxf[:2], top_k=1)
        v3_feat[t] = np.concatenate([
            sub_res[0][1].to_feature_vector()[idx21],
            sub_res[1][1].to_feature_vector()[idx21],
            mac_res.to_feature_vector()[idx21],
        ])
        last_sub, last_mac = sub_res, mac_res

    preds = {}
    for target, lag in [("y_pm24", 1), ("y_pm72", 3), ("y_rain24", 1)]:
        tr = np.arange(30, ns - lag - 2)
        y_tr = snap[target].values[tr].astype(int)
        sc_l = StandardScaler()
        clf_l = LogisticRegression(C=0.1, max_iter=300).fit(sc_l.fit_transform(X_ml_raw[tr]), y_tr)
        gb = HistGradientBoostingClassifier(max_depth=3, max_iter=50, learning_rate=0.05, l2_regularization=5.0, random_state=42)
        gb.fit(np.hstack([v3_feat[tr], X_ml_raw[tr]]), y_tr)
        sc_v = StandardScaler()
        clf_v = LogisticRegression(C=0.1, max_iter=300).fit(sc_v.fit_transform(v3_feat[tr]), y_tr)

        p_l = float(clf_l.predict_proba(sc_l.transform(X_ml_raw[-1:]))[0, 1])
        p_v = float(clf_v.predict_proba(sc_v.transform(v3_feat[-1:]))[0, 1])
        p_g = float(gb.predict_proba(np.hstack([v3_feat[-1:], X_ml_raw[-1:]]))[0, 1])
        preds[target] = {"logit": p_l, "v3_sup": p_v, "hybrid": 0.45 * p_v + 0.55 * p_g}

    # Check Open-Meteo 24h reference forecast from fut (purely for informational comparison)
    om_pm24 = float(fut["pm2_5"].iloc[:24].mean()) if len(fut) >= 24 else float("nan")
    om_rain24 = float(fut["precipitation"].iloc[:24].sum()) if len(fut) >= 24 else float("nan")

    last_row = snap.iloc[-1]
    return {
        "city": city_name,
        "time": str(last_row["time"]),
        "pm_thr": pm_thr,
        "pm25_now": float(last_row["c1_pm25"]),
        "pm25_24m": float(last_row["c1_pm25_24m"]),
        "wind10": float(last_row["c2_wind10"]),
        "wind_shear": float(last_row["c2_wind_shear"]),
        "dew_spread": float(last_row["c2_dew_spread"]),
        "rain24": float(last_row["c2_rain24"]),
        "c1_accum_risk": float(last_sub[0][1].system_risk),
        "c2_trap_risk": float(last_sub[1][1].system_risk),
        "v3_macro_risk": float(last_mac.system_risk),
        "v3_tension": float(last_mac.internal_tension),
        "preds": preds,
        "openmeteo_ref_pm24": om_pm24,
        "openmeteo_ref_rain24": om_rain24,
    }


def main() -> None:
    print("=== LIVE RADAR BỤI MỊN PM2.5 & THỜI TIẾT (Cập nhật 2026-11-26T18:00) ===")
    for key, name, thr in [("hanoi", "Hà Nội", 55.5), ("hcmc", "TP.HCM", 35.5)]:
        res = run_city_live(key, name, thr)
        print(f"\n[{res['city']}] Thời điểm: {res['time']} (Ngưỡng cảnh báo PM2.5 >= {res['pm_thr']:.1f} ug/m3)")
        print(f"  Hiện tại: PM2.5={res['pm25_now']:.1f} (TB 24h={res['pm25_24m']:.1f}), Gió 10m={res['wind10']:.1f} km/h, Shear={res['wind_shear']:+.1f}, DewSpread={res['dew_spread']:.1f}C, Mưa 24h={res['rain24']:.1f}mm")
        print(f"  Radar V3.0: Tích tụ bụi={res['c1_accum_risk']*100:.1f}% | Bẫy khí quyển={res['c2_trap_risk']*100:.1f}% | Tổng Risk={res['v3_macro_risk']*100:.1f}% | Tension={res['v3_tension']*100:.1f}%")
        p24 = res["preds"]["y_pm24"]
        p72 = res["preds"]["y_pm72"]
        prn = res["preds"]["y_rain24"]
        print(f"  Dự báo 24h tới PM2.5 >= {res['pm_thr']:.1f} : Logit={p24['logit']*100:5.1f}% | Hybrid(V3+GB)={p24['hybrid']*100:5.1f}% (Tham chiếu Open-Meteo TB 24h={res['openmeteo_ref_pm24']:.1f})")
        print(f"  Dự báo 24-72h PM2.5 >= {res['pm_thr']:.1f}: Logit={p72['logit']*100:5.1f}% | Hybrid(V3+GB)={p72['hybrid']*100:5.1f}%")
        print(f"  Dự báo 24h tới Mưa >= 5mm  : Logit={prn['logit']*100:5.1f}% | Hybrid(V3+GB)={prn['hybrid']*100:5.1f}% (Tham chiếu Open-Meteo Mưa 24h={res['openmeteo_ref_rain24']:.1f}mm)")


if __name__ == "__main__":
    main()
