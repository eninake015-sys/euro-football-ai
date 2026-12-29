import os
import requests
import pandas as pd

API_KEY = os.getenv("FOOTBALL_DATA_API_KEY")
BASE_URL = "https://api.football-data.org/v4/competitions/PL/matches"

def fetch_league_matches(output_path: str = "data/raw/premier_league_matches.csv") -> pd.DataFrame:
    if not API_KEY:
        raise ValueError("Missing FOOTBALL_DATA_API_KEY environment variable.")

    headers = {"X-Auth-Token": API_KEY}
    response = requests.get(BASE_URL, headers=headers, timeout=30)
    response.raise_for_status()

    payload = response.json()
    matches = payload.get("matches", [])

    rows = []
    for match in matches:
        score = match.get("score", {})
        full_time = score.get("fullTime", {})
        rows.append({
            "match_id": match.get("id"),
            "utc_date": match.get("utcDate"),
            "status": match.get("status"),
            "matchday": match.get("matchday"),
            "home_team": match.get("homeTeam", {}).get("name"),
            "away_team": match.get("awayTeam", {}).get("name"),
            "home_goals": full_time.get("home"),
            "away_goals": full_time.get("away"),
            "winner": score.get("winner"),
        })

    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    return df

if __name__ == "__main__":
    table = fetch_league_matches()
    print(f"Saved {len(table)} matches.")
    print(table.tail(5))
