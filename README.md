# BetWise AI

**AI-Powered Football Analytics and Prediction Platform**

Founded for Ethiopia · Built for international football audiences

BetWise AI is an informational football intelligence platform. It uses historical match data, statistical analysis, and machine learning to estimate match outcome probabilities and provide transparent insights.

> **Important:** This platform does **not** offer betting, deposits, withdrawals, wallets, or guaranteed predictions. It is analytics only.

---

## Current Status (MVP Foundation)

| Area | Status |
|------|--------|
| Historical match data | **11,740 real matches** (2015–2026) from football-data.co.uk |
| Team form + H2H features | Built (chronological, no leakage) |
| FastAPI backend | Working endpoints + OpenAPI docs |
| Baseline prediction | Transparent statistical baseline (`baseline-v0.1`) |
| Next.js web app | Functional dashboard consuming the API |
| Expo mobile | Project skeleton ready |
| PostgreSQL schema | Designed (SQL migration included) |
| Trained ML models | Baseline only — real Poisson/Logistic training script included |
| Ethiopian league data | Not yet available (requires paid provider) |
| Authentication | Architecture ready; simple JWT skeleton present |

---

## Tech Stack

- **Web:** Next.js 14, React, TypeScript, Tailwind CSS
- **Mobile:** React Native + Expo (TypeScript)
- **API:** Python 3.11+, FastAPI, Pydantic
- **Data / ML:** Pandas, NumPy, scikit-learn
- **Database:** PostgreSQL (schema ready); CSV-backed store for local MVP
- **Tooling:** Docker Compose (optional), PowerShell scripts for Windows

---

## Quick Start (Windows 11 + VS Code)

### Prerequisites

- Node.js 18+ (LTS recommended)
- Python 3.11 or 3.12
- Git
- (Optional) Docker Desktop
- (Optional) Expo Go app on your phone for mobile preview

### 1. Extract and open

```powershell
# Extract BetWise-AI.zip somewhere convenient, then:
cd BetWise-AI
code .
```

### 2. Configure environment

```powershell
copy .env.example .env
# Edit .env if needed (defaults work for local MVP)
```

### 3. One-command setup (recommended)

```powershell
.\scripts\setup.ps1
```

This installs Python and Node dependencies and prepares the project.

### 4. Start everything

```powershell
.\scripts\start.ps1
```

- API: http://localhost:8000  
- API docs: http://localhost:8000/docs  
- Web: http://localhost:3000  

### Manual start (if preferred)

**Backend**

```powershell
cd services\api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Web**

```powershell
cd apps\web
npm install
npm run dev
```

**Mobile (Expo)**

```powershell
cd apps\mobile
npm install
npx expo start
```

Then scan the QR code with Expo Go.

---

## Project Structure

```
BetWise-AI/
├── apps/
│   ├── web/                 # Next.js frontend
│   └── mobile/              # Expo React Native app
├── services/
│   ├── api/                 # FastAPI backend
│   └── ml-engine/           # Training & evaluation scripts
├── data/
│   ├── raw/                 # Original downloads (optional)
│   ├── processed/           # Clean matches, teams, form
│   └── training/            # ML feature matrices
├── database/
│   └── migrations/          # PostgreSQL schema
├── docs/                    # Architecture & guides
├── scripts/                 # setup.ps1, start.ps1, stop.ps1
├── infrastructure/          # Docker Compose
├── .env.example
├── docker-compose.yml
└── README.md
```

---

## API Overview

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health + data stats |
| GET | `/api/v1/matches` | List matches (filters, pagination) |
| GET | `/api/v1/matches/{id}` | Match detail + form + H2H |
| GET | `/api/v1/competitions` | Competitions |
| GET | `/api/v1/teams` | Teams (search) |
| GET | `/api/v1/predictions/{id}` | Baseline prediction |

Full interactive documentation: http://localhost:8000/docs

---

## Machine Learning

- Feature matrix: `data/training/features/match_features_v1.csv`
- Training script: `services/ml-engine/train_baseline.py`
- Models: Logistic Regression (1X2) + simple Poisson-inspired goals baseline
- Evaluation: accuracy, log-loss, Brier score (chronological split)
- Predictions are versioned and never claim high confidence without evidence

Run training:

```powershell
cd services\ml-engine
python train_baseline.py
```

---

## Environment Variables

See `.env.example`. Key variables:

| Variable | Purpose |
|----------|---------|
| `SECRET_KEY` | JWT / app secret (change in production) |
| `DATABASE_URL` | PostgreSQL connection (optional for MVP) |
| `API_FOOTBALL_KEY` | Future commercial data provider |
| `NEXT_PUBLIC_API_URL` | Web → API base URL (default `http://localhost:8000`) |

---

## What Works Today vs What Needs More

**Functional now**
- Real historical match data loading
- Match listing & detail with form/H2H
- Transparent baseline predictions
- Web dashboard consuming live API
- Health checks & smoke tests
- Project setup & start scripts for Windows

**Requires additional work / credentials**
- Ethiopian Premier League data (paid provider)
- Production-grade trained models + calibration
- Full user auth + profiles
- Live scores
- Push notifications
- Production PostgreSQL deployment
- App store builds

---

## License & Data Attribution

- Code: proprietary / all rights reserved (BetWise AI)
- Match results used in this MVP: football-data.co.uk (respect their terms for commercial use)
- StatsBomb Open Data available for future event-level features (attribution required)

---

## Support

This is an early foundation. Review `docs/` for architecture, data sources, and roadmap.
