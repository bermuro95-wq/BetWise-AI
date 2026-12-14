# BetWise AI — Data Quality Report

**Generated:** 2026-12-14  
**Ingestion run:** football-data.co.uk initial load

## Summary

| Metric                        | Value          |
|-------------------------------|----------------|
| Total matches processed       | 3,750          |
| Unique teams                  | 130            |
| Competitions                  | 6              |
| Date range                    | 2023-08-11 → 2026-05-24 |
| Matches with full-time scores | 3,750 (100%)   |
| Matches with shots data       | 3,749 (~100%)  |
| Matches with Bet365 odds      | 3,750 (100%)   |
| Duplicate match_ids detected  | 0 (by design of hash) |

## Breakdown by Competition

| Country  | Competition     | Matches |
|----------|-----------------|---------|
| England  | Premier League  | 1,140   |
| England  | Championship    | 552     |
| Spain    | La Liga         | 760     |
| Germany  | Bundesliga      | 612     |
| Italy    | Serie A         | 380     |
| France   | Ligue 1         | 306     |

## Missing / Incomplete Fields

- Season field is currently derived from match year only (simple heuristic). Will be improved with proper season mapping.
- No player-level data from this source.
- No xG from this source (StatsBomb / other providers required).
- No Ethiopian matches present (expected).

## Data Integrity Checks Passed

- All rows have home_team, away_team, match_date, FT scores.
- Result codes (H/D/A) consistent with scores.
- No invented values introduced by the ingestion script.

## Next Quality Actions

1. Add proper season labels (e.g. 2024/2025).
2. Compute team form (last 5 / last 10) from this dataset.
3. Compute head-to-head aggregates.
4. Ingest additional historical seasons from football-data.co.uk for longer training windows.
5. Integrate StatsBomb event data for richer features (shots location, xG where available).
6. Secure Ethiopian data source.
