import os
import math
import pandas as pd

DATA_PATH = "data/raw/premier_league_matches.csv"

def poisson_pmf(k: int, lam: float) -> float:
    return (math.exp(-lam) * (lam ** k)) / math.factorial(k)

def build_team_ratings(df: pd.DataFrame) -> tuple[dict, dict, float, float]:
    finished = df[df["status"] == "FINISHED"].dropna(subset=["home_goals", "away_goals"]).copy()
    if finished.empty:
        raise ValueError("No finished matches found yet.")

    league_home_avg = finished["home_goals"].mean()
    league_away_avg = finished["away_goals"].mean()

    teams = sorted(set(finished["home_team"]).union(set(finished["away_team"])))
    attack = {}
    defense = {}

    for team in teams:
        home_games = finished[finished["home_team"] == team]
        away_games = finished[finished["away_team"] == team]

        scored = home_games["home_goals"].sum() + away_games["away_goals"].sum()
        conceded = home_games["away_goals"].sum() + away_games["home_goals"].sum()
        games = max(len(home_games) + len(away_games), 1)

        league_avg = (league_home_avg + league_away_avg) / 2
        attack[team] = max((scored / games) / league_avg, 0.2)
        defense[team] = max((conceded / games) / league_avg, 0.2)

    return attack, defense, league_home_avg, league_away_avg

def predict_match(home_team: str, away_team: str, attack, defense, home_avg, away_avg, max_goals=6):
    lam_home = attack.get(home_team, 1.0) * defense.get(away_team, 1.0) * home_avg
    lam_away = attack.get(away_team, 1.0) * defense.get(home_team, 1.0) * away_avg

    home_win = draw = away_win = 0.0
    for h in range(max_goals + 1):
        for a in range(max_goals + 1):
            p = poisson_pmf(h, lam_home) * poisson_pmf(a, lam_away)
            if h > a:
                home_win += p
            elif h == a:
                draw += p
            else:
                away_win += p

    return lam_home, lam_away, home_win, draw, away_win

def main():
    df = pd.read_csv(DATA_PATH)
    attack, defense, home_avg, away_avg = build_team_ratings(df)

    upcoming = df[df["status"] != "FINISHED"].sort_values("utc_date").head(5)
    print("Next 5 upcoming matches & Poisson probabilities:\n")

    rows = []
    for _, row in upcoming.iterrows():
        h_team = row["home_team"]
        a_team = row["away_team"]
        lh, la, hw, d, aw = predict_match(h_team, a_team, attack, defense, home_avg, away_avg)
        rows.append({
            "date": str(row["utc_date"])[:10],
            "home": h_team,
            "away": a_team,
            "exp_goals": f"{lh:.2f}-{la:.2f}",
            "H%": round(hw * 100, 1),
            "D%": round(d * 100, 1),
            "A%": round(aw * 100, 1),
        })

    result = pd.DataFrame(rows)
    print(result.to_string(index=False))

if __name__ == "__main__":
    main()
