"""Walk-Forward Sports Analytics Backtest: English Premier League (with Pinnacle Odds) & NBA."""

import os
from collections import defaultdict, deque
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.preprocessing import StandardScaler

from core_bridge import AxisBounds, CouplingMode, FuzzyHypercubeEngine, PolarityMode

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def _build_v3_match_engine(X_tr: np.ndarray, names: List[str], pols: List[PolarityMode]) -> FuzzyHypercubeEngine:
    m = X_tr.mean(axis=0)
    s = np.maximum(X_tr.std(axis=0), 1e-6)
    axes = []
    for i, (nm, pol) in enumerate(zip(names, pols)):
        if pol == PolarityMode.Symmetric:
            lo, hi = m[i] - 3.0 * s[i], m[i] + 3.0 * s[i]
        elif pol == PolarityMode.OneSidedHigh:
            lo, hi = m[i] - 0.8 * s[i], m[i] + 3.0 * s[i]
        else:
            lo, hi = m[i] - 3.0 * s[i], m[i] + 0.8 * s[i]
        axes.append(AxisBounds(nm, float(lo), float(hi), float(3.0 * s[i]), polarity=pol))
    eng = FuzzyHypercubeEngine(axes, CouplingMode.StructuralPriorBlend)
    eng.auto_tune_from_history(X_tr, np.zeros_like(X_tr), epochs=5)
    return eng


# ==============================================================================
# 1. ENGLISH PREMIER LEAGUE (2016-2026, WITH PINNACLE MARKET ODDS)
# ==============================================================================
def build_epl_features() -> pd.DataFrame:
    df = pd.read_csv(os.path.join(DATA_DIR, "epl_matches.csv"))
    df["dt"] = pd.to_datetime(df["date"])
    df = df.sort_values("dt").reset_index(drop=True)

    elo = defaultdict(lambda: 1500.0)
    last_dt: Dict[str, pd.Timestamp] = {}
    hist_gd = defaultdict(lambda: deque(maxlen=10))
    hist_sot = defaultdict(lambda: deque(maxlen=10))
    hist_cor = defaultdict(lambda: deque(maxlen=10))
    hist_cards = defaultdict(lambda: deque(maxlen=10))
    hist_pts = defaultdict(lambda: deque(maxlen=5))
    prev_season = None

    rows = []
    for idx, r in df.iterrows():
        s = r["Season"]
        if prev_season is not None and s != prev_season:
            # Regress Elo 25% toward 1500 between seasons
            for k in list(elo.keys()):
                elo[k] = 0.75 * elo[k] + 0.25 * 1500.0
        prev_season = s

        ht, at = r["HomeTeam"], r["AwayTeam"]
        dt = r["dt"]

        # Strictly pre-match features
        eh, ea = elo[ht], elo[at]
        elo_diff = (eh + 55.0) - ea  # standard +55 home field Elo constant
        rest_h = min((dt - last_dt[ht]).days, 14) if ht in last_dt else 7
        rest_a = min((dt - last_dt[at]).days, 14) if at in last_dt else 7

        gd5_h = float(np.mean(list(hist_gd[ht])[-5:])) if hist_gd[ht] else 0.0
        gd5_a = float(np.mean(list(hist_gd[at])[-5:])) if hist_gd[at] else 0.0
        sot5_h = float(np.mean(list(hist_sot[ht])[-5:])) if hist_sot[ht] else 0.0
        sot5_a = float(np.mean(list(hist_sot[at])[-5:])) if hist_sot[at] else 0.0
        cor5_h = float(np.mean(list(hist_cor[ht])[-5:])) if hist_cor[ht] else 0.0
        cor5_a = float(np.mean(list(hist_cor[at])[-5:])) if hist_cor[at] else 0.0
        crd_h = float(np.mean(list(hist_cards[ht])[-5:])) if hist_cards[ht] else 1.5
        crd_a = float(np.mean(list(hist_cards[at])[-5:])) if hist_cards[at] else 1.5
        ppg5_h = float(np.mean(hist_pts[ht])) if hist_pts[ht] else 1.3
        ppg5_a = float(np.mean(hist_pts[at])) if hist_pts[at] else 1.3

        psh = float(r.get("PSH", np.nan))
        psd = float(r.get("PSD", np.nan))
        psa = float(r.get("PSA", np.nan))
        if not (np.isfinite(psh) and np.isfinite(psd) and np.isfinite(psa)):
            psh = float(r.get("B365H", np.nan))
            psd = float(r.get("B365D", np.nan))
            psa = float(r.get("B365A", np.nan))

        imp_sum = (1.0 / psh + 1.0 / psd + 1.0 / psa) if np.isfinite(psh) and psh > 1.0 else np.nan
        mkt_p_h = (1.0 / psh) / imp_sum if np.isfinite(imp_sum) else np.nan
        mkt_p_d = (1.0 / psd) / imp_sum if np.isfinite(imp_sum) else np.nan
        mkt_p_a = (1.0 / psa) / imp_sum if np.isfinite(imp_sum) else np.nan

        rows.append({
            "date": r["date"],
            "home": ht,
            "away": at,
            "y_home": int(r["FTR"] == "H"),
            "y_away_draw": int(r["FTR"] != "H"),
            "ftr": r["FTR"],
            "psh": psh, "psd": psd, "psa": psa,
            "mkt_p_h": mkt_p_h, "mkt_p_d": mkt_p_d, "mkt_p_a": mkt_p_a,
            "elo_diff": elo_diff,
            "sot_diff5": sot5_h - sot5_a,
            "gd_diff5": gd5_h - gd5_a,
            "cor_diff5": cor5_h - cor5_a,
            "rest_diff": float(rest_h - rest_a),
            "cards_sum5": crd_h + crd_a,
            "ppg_diff5": ppg5_h - ppg5_a,
            "n_hist": min(len(hist_gd[ht]), len(hist_gd[at])),
        })

        # Post-match update
        fthg, ftag = float(r["FTHG"]), float(r["FTAG"])
        exp_h = 1.0 / (1.0 + 10.0 ** (-elo_diff / 400.0))
        act_h = 1.0 if fthg > ftag else (0.5 if fthg == ftag else 0.0)
        k_elo = 24.0 * (1.0 + 0.25 * abs(fthg - ftag))
        elo[ht] = eh + k_elo * (act_h - exp_h)
        elo[at] = ea + k_elo * ((1.0 - act_h) - (1.0 - exp_h))
        last_dt[ht] = dt
        last_dt[at] = dt
        hist_gd[ht].append(fthg - ftag)
        hist_gd[at].append(ftag - fthg)
        if np.isfinite(r.get("HST", np.nan)) and np.isfinite(r.get("AST", np.nan)):
            hist_sot[ht].append(float(r["HST"]) - float(r["AST"]))
            hist_sot[at].append(float(r["AST"]) - float(r["HST"]))
        if np.isfinite(r.get("HC", np.nan)) and np.isfinite(r.get("AC", np.nan)):
            hist_cor[ht].append(float(r["HC"]) - float(r["AC"]))
            hist_cor[at].append(float(r["AC"]) - float(r["HC"]))
        if np.isfinite(r.get("HY", np.nan)) and np.isfinite(r.get("AY", np.nan)):
            hist_cards[ht].append(float(r["HY"]))
            hist_cards[at].append(float(r["AY"]))
        hist_pts[ht].append(3.0 if fthg > ftag else (1.0 if fthg == ftag else 0.0))
        hist_pts[at].append(3.0 if ftag > fthg else (1.0 if fthg == ftag else 0.0))

    res = pd.DataFrame(rows)
    return res[(res["n_hist"] >= 5) & res["mkt_p_h"].notna()].reset_index(drop=True)


def run_epl_backtest() -> None:
    df = build_epl_features()
    cube_cols = ["elo_diff", "sot_diff5", "gd_diff5", "cor_diff5", "rest_diff", "cards_sum5"]
    cube_pols = [PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]
    ml_cols = cube_cols + ["ppg_diff5"]
    idx21 = list(range(0, 18)) + [42, 43, 44]

    X_c = df[cube_cols].values.astype(float)
    X_ml = df[ml_cols].values.astype(float)
    y = df["y_home"].values.astype(int)
    n = len(df)
    START = 700  # ~2 seasons warmup

    v3_feats = np.zeros((n, 21))
    eng = None
    for t in range(START, n):
        if eng is None or (t - START) % 200 == 0:
            eng = _build_v3_match_engine(X_c[max(0, t - 600) : t], cube_cols, cube_pols)
        res = eng.infer(X_c[t], np.zeros(6), top_k=1)
        v3_feats[t] = res.to_feature_vector()[idx21]

    eval_idx = np.arange(START, n)
    p_v3 = np.zeros(len(eval_idx))
    p_lg = np.zeros(len(eval_idx))
    p_gb = np.zeros(len(eval_idx))
    p_hy = np.zeros(len(eval_idx))
    p_mkt_hy = np.zeros(len(eval_idx))

    sc_v = clf_v = sc_l = clf_l = gb = None
    last_fit = -999
    for k, t in enumerate(eval_idx):
        if clf_l is None or (k - last_fit) >= 150:
            last_fit = k
            tr = np.arange(max(0, t - 1200), t)
            if k == 0:
                eng0 = _build_v3_match_engine(X_c[:t], cube_cols, cube_pols)
                for ti in range(t):
                    v3_feats[ti] = eng0.infer(X_c[ti], np.zeros(6), top_k=1).to_feature_vector()[idx21]
            sc_v = StandardScaler()
            clf_v = LogisticRegression(C=0.1, max_iter=300).fit(sc_v.fit_transform(v3_feats[tr]), y[tr])
            sc_l = StandardScaler()
            clf_l = LogisticRegression(C=0.1, max_iter=300).fit(sc_l.fit_transform(X_ml[tr]), y[tr])
            gb = HistGradientBoostingClassifier(max_depth=3, max_iter=40, learning_rate=0.05, l2_regularization=10.0, random_state=42)
            gb.fit(np.hstack([v3_feats[tr], X_ml[tr]]), y[tr])

        p_v3[k] = float(clf_v.predict_proba(sc_v.transform(v3_feats[t : t + 1]))[0, 1])
        p_lg[k] = float(clf_l.predict_proba(sc_l.transform(X_ml[t : t + 1]))[0, 1])
        p_gb[k] = float(gb.predict_proba(np.hstack([v3_feats[t : t + 1], X_ml[t : t + 1]]))[0, 1])
        p_hy[k] = 0.45 * p_v3[k] + 0.55 * p_gb[k]
        p_mkt_hy[k] = 0.70 * df["mkt_p_h"].values[t] + 0.30 * p_hy[k]

    y_ev = y[eval_idx]
    mkt_h = df["mkt_p_h"].values[eval_idx]
    elo_ev = df["elo_diff"].values[eval_idx]

    print(f"=== 1. NGOẠI HẠNG ANH (EPL) WALK-FORWARD ({df['date'].iloc[START]} -> {df['date'].iloc[-1]}, N={len(eval_idx)} matches) ===", flush=True)
    print(f"Target: Home Win (Base rate={y_ev.mean()*100:.1f}%)", flush=True)
    for nm, pr in [
        ("Pinnacle Closing Odds", mkt_h),
        ("Elo Rating Only", 1.0 / (1.0 + np.exp(-elo_ev / 170.0))),
        ("V3.0 Supervised Head", p_v3),
        ("Logistic Regression", p_lg),
        ("HistGradientBoosting", p_gb),
        ("Hybrid (V3.0 + HistGB)", p_hy),
        ("Meta (70% Mkt + 30% Hyb)", p_mkt_hy),
    ]:
        auc = roc_auc_score(y_ev, pr)
        ll = log_loss(y_ev, np.clip(pr, 1e-4, 1 - 1e-4))
        acc = float(((pr >= 0.5).astype(int) == y_ev).mean() * 100.0)
        print(f"  {nm:<26} | AUC={auc:.4f} | LogLoss={ll:.4f} | Acc={acc:5.1f}%", flush=True)

    # Check betting simulation against Pinnacle closing odds (strict test of real edge!)
    psh_ev = df["psh"].values[eval_idx]
    print("\n  --- Pinnacle Closing Odds Value Test (Flat 1u bet when Model > Market + edge) ---")
    for nm, pr in [("V3.0 Supervised", p_v3), ("Logistic", p_lg), ("Hybrid (V3+GB)", p_hy)]:
        for edge in (0.03, 0.06):
            bets = pr >= (mkt_h + edge)
            if bets.sum() >= 30:
                pnl = np.where(y_ev[bets] == 1, psh_ev[bets] - 1.0, -1.0)
                roi = float(pnl.mean() * 100.0)
                win = float(y_ev[bets].mean() * 100.0)
                print(f"    {nm:<16} (edge>={edge*100:.0f}%): N={bets.sum():4d} | Win={win:5.1f}% | ROI={roi:+5.2f}%", flush=True)


# ==============================================================================
# 2. NBA DAILY BASKETBALL (2020-2026, 7,500+ GAMES)
# ==============================================================================
def build_nba_features() -> Tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(os.path.join(DATA_DIR, "nba_games.csv"))
    df["dt"] = pd.to_datetime(df["date"])
    df = df.sort_values(["dt", "event_id"]).reset_index(drop=True)

    elo = defaultdict(lambda: 1500.0)
    last_dt: Dict[str, pd.Timestamp] = {}
    recent_dates = defaultdict(lambda: deque(maxlen=15))
    hist_margin = defaultdict(lambda: deque(maxlen=15))
    prev_season = None

    rows_done, rows_up = [], []
    for _, r in df.iterrows():
        s = int(r["season"])
        if prev_season is not None and s != prev_season:
            for k in list(elo.keys()):
                elo[k] = 0.75 * elo[k] + 0.25 * 1500.0
        prev_season = s

        ht, at = r["home"], r["away"]
        dt = r["dt"]
        eh, ea = elo[ht], elo[at]
        elo_diff = (eh + 70.0) - ea  # ~2.5 pts home court advantage
        rest_h = min((dt - last_dt[ht]).days, 7) if ht in last_dt else 4
        rest_a = min((dt - last_dt[at]).days, 7) if at in last_dt else 4
        b2b_h = int(rest_h == 1)
        b2b_a = int(rest_a == 1)
        g7_h = sum(1 for d in recent_dates[ht] if 0 < (dt - d).days <= 7)
        g7_a = sum(1 for d in recent_dates[at] if 0 < (dt - d).days <= 7)

        m10_h = float(np.mean(list(hist_margin[ht])[-10:])) if hist_margin[ht] else 0.0
        m10_a = float(np.mean(list(hist_margin[at])[-10:])) if hist_margin[at] else 0.0
        m3_h = float(np.mean(list(hist_margin[ht])[-3:])) if hist_margin[ht] else 0.0
        m3_a = float(np.mean(list(hist_margin[at])[-3:])) if hist_margin[at] else 0.0
        std_h = float(np.std(list(hist_margin[ht])[-10:])) if len(hist_margin[ht]) >= 3 else 10.0
        std_a = float(np.std(list(hist_margin[at])[-10:])) if len(hist_margin[at]) >= 3 else 10.0

        feat = {
            "date": r["date"],
            "home": ht,
            "away": at,
            "elo_diff": elo_diff,
            "net10_diff": m10_h - m10_a,
            "net3_diff": m3_h - m3_a,
            "rest_diff": float(rest_h - rest_a),
            "g7_diff": float(g7_h - g7_a),
            "vol_sum": std_h + std_a,
            "b2b_diff": float(b2b_a - b2b_h),  # +1 if away is on B2B and home is rested!
            "n_hist": min(len(hist_margin[ht]), len(hist_margin[at])),
        }

        if bool(r["completed"]) and np.isfinite(r["home_pts"]) and np.isfinite(r["away_pts"]):
            hp, ap = float(r["home_pts"]), float(r["away_pts"])
            feat["y_home"] = int(hp > ap)
            rows_done.append(feat)

            exp_h = 1.0 / (1.0 + 10.0 ** (-elo_diff / 400.0))
            act_h = 1.0 if hp > ap else 0.0
            mov = np.log(abs(hp - ap) + 1.0) * (2.2 / ((elo_diff * (1 if hp > ap else -1)) * 0.001 + 2.2))
            k_elo = 20.0 * mov
            elo[ht] = eh + k_elo * (act_h - exp_h)
            elo[at] = ea + k_elo * ((1.0 - act_h) - (1.0 - exp_h))
            last_dt[ht] = dt
            last_dt[at] = dt
            recent_dates[ht].append(dt)
            recent_dates[at].append(dt)
            hist_margin[ht].append(hp - ap)
            hist_margin[at].append(ap - hp)
        elif str(r["date"]) >= "2026-11-27" and str(r["date"]) <= "2026-11-29":
            rows_up.append(feat)

    done_df = pd.DataFrame(rows_done)
    done_df = done_df[done_df["n_hist"] >= 5].reset_index(drop=True)
    return done_df, pd.DataFrame(rows_up)


def run_nba_backtest() -> None:
    df, upcoming = build_nba_features()
    cube_cols = ["elo_diff", "net10_diff", "net3_diff", "rest_diff", "g7_diff", "vol_sum"]
    cube_pols = [PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]
    ml_cols = cube_cols + ["b2b_diff"]
    idx21 = list(range(0, 18)) + [42, 43, 44]

    X_c = df[cube_cols].values.astype(float)
    X_ml = df[ml_cols].values.astype(float)
    y = df["y_home"].values.astype(int)
    n = len(df)
    START = 1200

    v3_feats = np.zeros((n, 21))
    eng = None
    for t in range(START, n):
        if eng is None or (t - START) % 400 == 0:
            eng = _build_v3_match_engine(X_c[max(0, t - 1000) : t], cube_cols, cube_pols)
        v3_feats[t] = eng.infer(X_c[t], np.zeros(6), top_k=1).to_feature_vector()[idx21]

    eval_idx = np.arange(START, n)
    p_v3 = np.zeros(len(eval_idx))
    p_lg = np.zeros(len(eval_idx))
    p_gb = np.zeros(len(eval_idx))
    p_hy = np.zeros(len(eval_idx))

    sc_v = clf_v = sc_l = clf_l = gb = None
    last_fit = -999
    for k, t in enumerate(eval_idx):
        if clf_l is None or (k - last_fit) >= 250:
            last_fit = k
            tr = np.arange(max(0, t - 2000), t)
            if k == 0:
                eng0 = _build_v3_match_engine(X_c[:t], cube_cols, cube_pols)
                for ti in range(t):
                    v3_feats[ti] = eng0.infer(X_c[ti], np.zeros(6), top_k=1).to_feature_vector()[idx21]
            sc_v = StandardScaler()
            clf_v = LogisticRegression(C=0.1, max_iter=300).fit(sc_v.fit_transform(v3_feats[tr]), y[tr])
            sc_l = StandardScaler()
            clf_l = LogisticRegression(C=0.1, max_iter=300).fit(sc_l.fit_transform(X_ml[tr]), y[tr])
            gb = HistGradientBoostingClassifier(max_depth=3, max_iter=50, learning_rate=0.05, l2_regularization=10.0, random_state=42)
            gb.fit(np.hstack([v3_feats[tr], X_ml[tr]]), y[tr])

        p_v3[k] = float(clf_v.predict_proba(sc_v.transform(v3_feats[t : t + 1]))[0, 1])
        p_lg[k] = float(clf_l.predict_proba(sc_l.transform(X_ml[t : t + 1]))[0, 1])
        p_gb[k] = float(gb.predict_proba(np.hstack([v3_feats[t : t + 1], X_ml[t : t + 1]]))[0, 1])
        p_hy[k] = 0.45 * p_v3[k] + 0.55 * p_gb[k]

    y_ev = y[eval_idx]
    elo_ev = df["elo_diff"].values[eval_idx]
    p_elo = 1.0 / (1.0 + 10.0 ** (-elo_ev / 400.0))

    print(f"\n\n=== 2. NBA BASKETBALL WALK-FORWARD ({df['date'].iloc[START]} -> {df['date'].iloc[-1]}, N={len(eval_idx)} games) ===", flush=True)
    print(f"Target: Home Team Win (Base Home Win={y_ev.mean()*100:.1f}%)", flush=True)
    for nm, pr in [
        ("Elo Rating Only", p_elo),
        ("V3.0 Supervised Head", p_v3),
        ("Logistic Regression", p_lg),
        ("HistGradientBoosting", p_gb),
        ("Hybrid (V3.0 + HistGB)", p_hy),
    ]:
        auc = roc_auc_score(y_ev, pr)
        ll = log_loss(y_ev, np.clip(pr, 1e-4, 1 - 1e-4))
        acc = float(((pr >= 0.5).astype(int) == y_ev).mean() * 100.0)
        conf = np.abs(pr - 0.5)
        hi = conf >= np.quantile(conf, 0.70)
        hi_acc = float(((pr[hi] >= 0.5).astype(int) == y_ev[hi]).mean() * 100.0)
        print(f"  {nm:<24} | AUC={auc:.4f} | LogLoss={ll:.4f} | Acc={acc:5.1f}% | Top-30% Conf Acc={hi_acc:5.1f}%", flush=True)

    # Live next NBA slate
    if len(upcoming) > 0:
        print(f"\n--- NEXT NBA SLATE PREDICTIONS ({upcoming['date'].iloc[0]}) ---", flush=True)
        for _, ur in upcoming.head(10).iterrows():
            xc_u = np.array([[ur[c] for c in cube_cols]], dtype=float)
            xml_u = np.array([[ur[c] for c in ml_cols]], dtype=float)
            v3_u = eng.infer(xc_u[0], np.zeros(6), top_k=1).to_feature_vector()[idx21].reshape(1, -1)
            pv = float(clf_v.predict_proba(sc_v.transform(v3_u))[0, 1])
            pl = float(clf_l.predict_proba(sc_l.transform(xml_u))[0, 1])
            pg = float(gb.predict_proba(np.hstack([v3_u, xml_u]))[0, 1])
            ph = 0.45 * pv + 0.55 * pg
            pick = ur["home"] if ph >= 0.5 else ur["away"]
            conf_pct = max(ph, 1.0 - ph) * 100.0
            print(f"  {ur['date']} | {ur['away']:>3} @ {ur['home']:<3} | EloDiff={ur['elo_diff']:+5.0f}, RestDiff={ur['rest_diff']:+2.0f}d | Pick={pick} ({conf_pct:5.1f}% | LogitHome={pl*100:4.1f}%)", flush=True)


if __name__ == "__main__":
    run_epl_backtest()
    run_nba_backtest()
