"""Fetch multi-season English Premier League (with odds & box stats) + NBA daily games."""

from concurrent.futures import ThreadPoolExecutor, as_completed
import io
import os
import pandas as pd
import requests

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0"}


def fetch_epl_seasons() -> pd.DataFrame:
    seasons = ["1617", "1718", "1819", "1920", "2021", "2122", "2223", "2324", "2425", "2526", "2627"]
    keep_cols = ["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR", "HTHG", "HTAG", "HS", "AS", "HST", "AST", "HC", "AC", "HF", "AF", "HY", "AY", "B365H", "B365D", "B365A", "PSH", "PSD", "PSA"]
    frames = []
    for s in seasons:
        url = f"https://www.football-data.co.uk/mmz4281/{s}/E0.csv"
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        df = pd.read_csv(io.BytesIO(r.content))
        df["Season"] = s
        avail = [c for c in keep_cols if c in df.columns] + ["Season"]
        df = df[avail].dropna(subset=["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"])
        df["dt"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
        df = df.dropna(subset=["dt"])
        frames.append(df)
    full = pd.concat(frames, ignore_index=True).sort_values("dt").reset_index(drop=True)
    full["date"] = full["dt"].dt.strftime("%Y-%m-%d")
    full.to_csv(os.path.join(DATA_DIR, "epl_matches.csv"), index=False)
    return full


def _fetch_nba_team_season(team_id: str, season: int) -> list:
    url = f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{team_id}/schedule?season={season}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=8)
        if r.status_code != 200:
            return []
        evs = r.json().get("events", [])
    except Exception:
        return []
    rows = []
    for ev in evs:
        st = ev.get("seasonType", {}).get("name", "")
        if "Preseason" in st:
            continue
        comp = ev.get("competitions", [{}])[0]
        comps = comp.get("competitors", [])
        if len(comps) != 2:
            continue
        home = next((c for c in comps if c.get("homeAway") == "home"), None)
        away = next((c for c in comps if c.get("homeAway") == "away"), None)
        if not home or not away:
            continue
        h_sc = home.get("score", {}).get("value") if isinstance(home.get("score"), dict) else None
        a_sc = away.get("score", {}).get("value") if isinstance(away.get("score"), dict) else None
        status_done = comp.get("status", {}).get("type", {}).get("completed", False)
        rows.append({
            "event_id": str(ev.get("id")),
            "date": str(ev.get("date", ""))[:10],
            "season": season,
            "season_type": st,
            "home": home["team"]["abbreviation"],
            "away": away["team"]["abbreviation"],
            "home_pts": float(h_sc) if h_sc is not None else float("nan"),
            "away_pts": float(a_sc) if a_sc is not None else float("nan"),
            "completed": bool(status_done),
        })
    return rows


def fetch_nba_seasons() -> pd.DataFrame:
    teams_j = requests.get("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams", headers=HEADERS, timeout=10).json()
    t_ids = [t["team"]["id"] for t in teams_j["sports"][0]["leagues"][0]["teams"]]
    tasks = [(tid, s) for tid in t_ids for s in range(2023, 2028)]
    all_rows = []
    with ThreadPoolExecutor(max_workers=16) as ex:
        futs = [ex.submit(_fetch_nba_team_season, tid, s) for tid, s in tasks]
        for f in as_completed(futs):
            all_rows.extend(f.result())
    df = pd.DataFrame(all_rows).drop_duplicates(subset=["event_id"]).sort_values(["date", "event_id"]).reset_index(drop=True)
    df.to_csv(os.path.join(DATA_DIR, "nba_games.csv"), index=False)
    return df


def main() -> None:
    epl_p = os.path.join(DATA_DIR, "epl_matches.csv")
    epl = pd.read_csv(epl_p) if os.path.exists(epl_p) else fetch_epl_seasons()
    print(f"EPL matches saved: {len(epl)} | {epl['date'].iloc[0]} -> {epl['date'].iloc[-1]}", flush=True)
    nba = fetch_nba_seasons()
    done_nba = nba[nba["completed"]].dropna(subset=["home_pts", "away_pts"])
    upcoming = nba[(~nba["completed"]) & (nba["date"] >= "2026-11-26")].head(20)
    print(f"NBA games saved  : {len(done_nba)} completed ({done_nba['date'].iloc[0]} -> {done_nba['date'].iloc[-1]}), upcoming={len(nba[~nba['completed']])}", flush=True)
    if len(upcoming) > 0:
        print(f"  Next slate sample: {upcoming['date'].iloc[0]} -> {upcoming['away'].iloc[0]} @ {upcoming['home'].iloc[0]}", flush=True)


if __name__ == "__main__":
    main()
