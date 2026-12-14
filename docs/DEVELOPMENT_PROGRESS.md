# BetWise AI — Development Progress Report

**Last updated:** 2026-12-14  
**Current phase:** Phase 2 — Deeper Data + Backend Scaffolding (completed for this increment)

---

## Session Summary

### Data Expansion
- Expanded football-data.co.uk coverage from ~3.7k to **11,740 real matches**.
- Date range now: **2015-08-08 → 2026-05-24**.
- Competitions: Premier League (4,180), La Liga (1,900), Serie A (1,900), Ligue 1 (1,678), Bundesliga (1,530), Championship (552).
- Teams: 161 unique.

### Feature Engineering (No Data Leakage)
- Built chronological **team form** (last 5 / last 10 points, goals, venue-specific form).
- Built **head-to-head** meeting counts and results.
- Output: `data/processed/statistics/team_form.csv` + `data/training/features/match_features_v1.csv`.
- Features for each match use **only prior matches** (append-after-record pattern).

### FastAPI Backend (Working)
- Scaffolded `services/api` with clean structure.
- Endpoints live and tested:
  - `GET /health`
  - `GET /api/v1/matches` (filter, pagination)
  - `GET /api/v1/matches/{id}` (detail + form + H2H)
  - `GET /api/v1/competitions`
  - `GET /api/v1/teams`
  - `GET /api/v1/predictions/{match_id}` (transparent baseline-v0.1)
- In-memory CSV data store (will be replaced by PostgreSQL).
- Interactive docs at `/docs`.

### Testing
- 6 smoke tests written and **all passed**:
  - health, list matches, competitions, team search, match detail + prediction, 404 handling.

### Database
- Full initial schema already designed (`database/migrations/001_initial_schema.sql`).
- Not yet running against a live PostgreSQL instance in this environment (no server installed). SQLite / aiosqlite ready as interim option.

---

## What Was Explicitly Not Done (Honest)

- No trained ML models yet (only a transparent statistical baseline labelled as such).
- No authentication / user accounts yet.
- No Ethiopian match data (still blocked on paid source decision).
- No live scores.
- No web or mobile frontend yet.
- No admin dashboard yet.

---

## Files Created / Modified This Phase

**Scripts**
- `scripts/ingest_football_data_uk.py` (re-run on expanded data)
- `scripts/build_team_form_and_h2h.py` (new)

**Data**
- Expanded `data/raw/football_data/**`
- Updated `data/processed/matches/matches.csv` (11,740 rows)
- `data/processed/statistics/team_form.csv`
- `data/training/features/match_features_v1.csv`

**API**
- `services/api/app/main.py`
- `services/api/app/core/config.py`
- `services/api/app/schemas/match.py`
- `services/api/app/services/data_loader.py`
- `services/api/app/api/v1/{matches,competitions,teams,predictions}.py`
- `services/api/requirements.txt`
- `services/api/tests/test_api_smoke.py`

---

## How to Run the API Locally

```bash
cd services/api
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
# then open http://localhost:8000/docs
```

---

## Next Recommended Steps

1. Install scikit-learn / statsmodels and train first real Poisson + logistic models on the feature matrix (chronological split).
2. Persist predictions to a `predictions.csv` / future DB table with model version.
3. Add basic JWT auth + user registration (SQLite or Postgres).
4. Begin Next.js web dashboard consuming these endpoints.
5. Founder decision still needed on Ethiopian data provider.

---

## Decisions Still Open

| # | Decision | Status |
|---|----------|--------|
| 1 | Paid provider for Ethiopian / African data | Awaiting founder |
| 2 | Licensing of football-data.co.uk odds for production | Awaiting founder |
| 3 | MVP geography priority | Awaiting founder |
