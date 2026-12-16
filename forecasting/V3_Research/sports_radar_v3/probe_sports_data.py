"""Fast probe (<10s) of ESPN NBA, ESPN EPL, and football-data.co.uk."""

import requests

HEADERS = {"User-Agent": "Mozilla/5.0"}

for url, label in [
    ("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261127", "ESPN NBA 2026-11-27"),
    ("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams", "ESPN NBA teams"),
    ("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/1/schedule?season=2025", "ESPN NBA team 1 schedule 2025"),
    ("https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard?dates=20261121-20261130", "ESPN EPL Nov 2026"),
    ("https://www.football-data.co.uk/mmz4281/2526/E0.csv", "football-data EPL 2526"),
]:
    try:
        r = requests.get(url, headers=HEADERS, timeout=6)
        print(f"  {label:<32} -> status={r.status_code}, bytes={len(r.content)}", flush=True)
        if r.status_code == 200 and "scoreboard" in url:
            evs = r.json().get("events", [])
            print(f"     events={len(evs)} | sample={evs[0].get('shortName') if evs else 'none'}", flush=True)
        if r.status_code == 200 and "schedule" in url:
            evs = r.json().get("events", [])
            print(f"     schedule events={len(evs)}", flush=True)
    except Exception as e:
        print(f"  {label:<32} -> err: {type(e).__name__}: {e}", flush=True)
