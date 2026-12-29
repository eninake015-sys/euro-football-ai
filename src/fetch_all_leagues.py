import os
import time
import requests
import pandas as pd

API_KEY = os.getenv("FOOTBALL_DATA_API_KEY")
LEAGUES = {
    "PL": "premier_league",
    "PD": "la_liga",
    "BL1": "bundesliga",
    "SA": "serie_a",
    "FL1": "ligue_1",
}

def fetch_all(output_path: str = "data/processed/euro_top5_matches.csv") -> pd.DataFrame:
    if not API_KEY:
        raise ValueError("Missing FOOTBALL_DATA_API_KEY environment variable.")

    headers = {"X-Auth-Token": API_KEY}
    all_rows = []

    for code, slug in LEAGUES.items():
        url = f"https://api.football-data.org/v4/competitions/{code}/matches"
        resp = requests.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
        matches = resp.json().get("matches", [])

        for m in matches:
            score = m.get("score", {})
            ft = score.get("fullTime", {})
            all_rows.append({
                "league_code": code,
                "league": slug,
                "match_id": m.get("id"),
                "utc_date": m.get("utcDate"),
                "status": m.get("status"),
                "matchday": m.get("matchday"),
                "home_team": m.get("homeTeam", {}).get("name"),
                "away_team": m.get("awayTeam", {}).get("name"),
                "home_goals": ft.get("home"),
                "away_goals": ft.get("away"),
                "winner": score.get("winner"),
            })

        print(f"Fetched {len(matches)} matches for {code}")
        time.sleep(7)

    df = pd.DataFrame(all_rows)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    return df

if __name__ == "__main__":
    table = fetch_all()
    print(f"Total saved: {len(table)} matches.")
