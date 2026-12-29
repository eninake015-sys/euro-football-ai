import math
import pandas as pd

DATA_PATH = "data/processed/euro_top5_matches.csv"

def poisson_pmf(k: int, lam: float) -> float:
    return (math.exp(-lam) * (lam ** k)) / math.factorial(k)

def predict_league(df_league: pd.DataFrame, max_goals: int = 6) -> pd.DataFrame:
    finished = df_league[df_league["status"] == "FINISHED"].dropna(subset=["home_goals", "away_goals"]).copy()
    upcoming = df_league[df_league["status"] != "FINISHED"].sort_values("utc_date").head(3)

    if finished.empty or upcoming.empty:
        return pd.DataFrame()

    home_avg = finished["home_goals"].mean()
    away_avg = finished["away_goals"].mean()
    league_avg = max((home_avg + away_avg) / 2, 0.2)

    teams = sorted(set(finished["home_team"]).union(set(finished["away_team"])))
    attack, defense = {}, {}

    for team in teams:
        h_games = finished[finished["home_team"] == team]
        a_games = finished[finished["away_team"] == team]
        scored = h_games["home_goals"].sum() + a_games["away_goals"].sum()
        conceded = h_games["away_goals"].sum() + a_games["home_goals"].sum()
        games = max(len(h_games) + len(a_games), 1)

        attack[team] = max((scored / games) / league_avg, 0.25)
        defense[team] = max((conceded / games) / league_avg, 0.25)

    rows = []
    for _, row in upcoming.iterrows():
        h_team, a_team = row["home_team"], row["away_team"]
        lam_h = attack.get(h_team, 1.0) * defense.get(a_team, 1.0) * home_avg
        lam_a = attack.get(a_team, 1.0) * defense.get(h_team, 1.0) * away_avg

        hw = d = aw = 0.0
        for h in range(max_goals + 1):
            for a in range(max_goals + 1):
                p = poisson_pmf(h, lam_h) * poisson_pmf(a, lam_a)
                if h > a:
                    hw += p
                elif h == a:
                    d += p
                else:
                    aw += p

        rows.append({
            "league": row["league_code"],
            "date": str(row["utc_date"])[:10],
            "match": f"{h_team} vs {a_team}",
            "xG": f"{lam_h:.2f}-{lam_a:.2f}",
            "H%": round(hw * 100, 1),
            "D%": round(d * 100, 1),
            "A%": round(aw * 100, 1),
        })

    return pd.DataFrame(rows)

def main():
    df = pd.read_csv(DATA_PATH)
    frames = [predict_league(g) for _, g in df.groupby("league_code")]
    frames = [f for f in frames if not f.empty]
    out = pd.concat(frames, ignore_index=True)
    print(out.to_string(index=False))

if __name__ == "__main__":
    main()
