# BetWise AI — Football Data Source Registry

Last updated: 2026-12-14

## Active Free Sources

### 1. football-data.co.uk
- **URL**: https://www.football-data.co.uk/
- **Type**: Historical results + bookmaker odds + basic match statistics
- **Format**: CSV (one file per division per season)
- **Coverage**: Major European leagues from ~1993/94 onwards
- **Licensing**: Free for private individuals; commercial / automated / AI training use restricted — review before production commercial use
- **Attribution**: Required (see site notes)
- **Status in project**: Downloaded recent seasons for E0, E1, D1, SP1, I1, F1
- **Local path**: `data/raw/football_data/`

### 2. StatsBomb Open Data (Hudl)
- **URL**: https://github.com/statsbomb/open-data
- **Type**: Event-level data, lineups, matches, competitions, selected 360 frames
- **Format**: JSON
- **Coverage**: ~24 competitions, ~80 competition-seasons, ~4,000 matches (as of late 2026)
- **Licensing**: Free with attribution; research and non-commercial friendly. Check current StatsBomb terms for commercial products.
- **Status in project**: competitions.json + sample matches downloaded
- **Local path**: `data/raw/statsbomb/`

### 3. openfootball / football.json
- **URL**: https://github.com/openfootball
- **Type**: Fixtures and results in JSON / Football.TXT
- **Format**: JSON
- **Coverage**: Many European leagues, World Cups, some African competitions
- **Licensing**: Creative Commons Zero (CC0) / public domain style
- **Status in project**: EPL 2024/25 sample
- **Local path**: `data/raw/openfootball/`

## Ethiopian / African Coverage Status

| Source              | Ethiopian Premier League | Notes |
|---------------------|--------------------------|-------|
| StatsBomb Open Data | No                       | Not present in competitions.json |
| football-data.co.uk | No                       | European focus |
| openfootball        | Limited / none confirmed | Needs deeper investigation |
| FootyStats          | Yes (paid CSV/API)       | Commercial |
| API-Football        | Likely (paid)            | Requires key |
| Official federation | Sparse structured data   | Manual research required |

**Action required**: Founder decision on paid data provider for Ethiopian coverage.

## Planned Provider Adapter Architecture

All providers will implement a common interface:

```
class BaseFootballProvider:
    def list_competitions()
    def list_seasons(competition_id)
    def get_matches(competition_id, season_id, ...)
    def get_teams(...)
    def get_standings(...)
```

This allows switching or combining providers without rewriting the ML or API layers.
