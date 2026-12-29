# Euro Football AI

Beginner-friendly Python pipeline for collecting European football match data and building match-winner, player-role, and scouting models.

## Current Status
- `src/fetch_matches.py`: Fetches Premier League match data from `football-data.org` into `data/raw/premier_league_matches.csv`.

## Quick Start
$env:FOOTBALL_DATA_API_KEY="your_token_here"
python src\fetch_matches.py

## Notes
- Free-tier `football-data.org` access covers match fixtures/results (10 requests/minute) rather than full player-level event stats.
- Outputs are probabilistic analytics, not betting advice.
