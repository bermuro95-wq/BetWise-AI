# BetWise AI — System Architecture (Foundation)

**Version:** 0.1  
**Date:** 2026-12-14

## High-Level Overview

```
┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
│  Next.js Web    │   │ React Native    │   │ Admin Dashboard │
│  (apps/web)     │   │ (apps/mobile)   │   │ (apps/admin)    │
└────────┬────────┘   └────────┬────────┘   └────────┬────────┘
         │                     │                     │
         └─────────────────────┼─────────────────────┘
                               │ HTTPS / JWT
                     ┌─────────▼─────────┐
                     │   FastAPI Gateway │
                     │  (services/api)   │
                     └─────────┬─────────┘
           ┌───────────────────┼───────────────────┐
           │                   │                   │
┌──────────▼──────────┐ ┌──────▼──────┐ ┌──────────▼──────────┐
│  Data Ingestion     │ │  ML Engine  │ │  PostgreSQL         │
│  (services/         │ │  (services/ │ │  + migrations       │
│   data-ingestion)   │ │   ml-engine)│ │                     │
└──────────┬──────────┘ └──────┬──────┘ └─────────────────────┘
           │                   │
           ▼                   ▼
    External Providers    Trained Models
    (StatsBomb,           + Feature Store
     football-data.co.uk,   (data/processed,
     future API-Football)   data/training)
```

## Design Principles

1. **Provider-agnostic data layer** — adapters isolate each external source.
2. **Chronological integrity** — features for a match use only pre-kickoff data.
3. **Transparent AI** — every prediction stores model version + data timestamp.
4. **Security by default** — secrets only in environment, RBAC on admin, no privileged keys in frontend.
5. **Multilingual from day one** — English / Amharic / Afaan Oromo strings organized for i18n.
6. **No betting execution** — informational analytics only.

## Current Implementation Status

| Component              | Status        | Notes |
|------------------------|---------------|-------|
| Monorepo structure     | Done          | Created |
| Data directory layout  | Done          | Matches specification |
| football-data.co.uk    | Ingested      | 3,750 matches → processed CSVs |
| StatsBomb sample       | Downloaded    | competitions + sample matches |
| PostgreSQL schema      | Designed      | `001_initial_schema.sql` |
| FastAPI skeleton       | Not started   | Next phase |
| ML training pipeline   | Not started   | After more historical data |
| Web / Mobile / Admin   | Not started   | After API foundation |
| Ethiopian data         | Blocked       | Needs paid source decision |

## Recommended Next Technical Steps

1. Install core Python backend dependencies (FastAPI, SQLAlchemy, Pydantic, Alembic).
2. Implement basic FastAPI app with health check + matches list endpoint reading from processed CSVs (or SQLite for local dev).
3. Expand historical seasons from football-data.co.uk (2015–2023) for better ML training windows.
4. Build team form & head-to-head feature generators.
5. Train first baseline models (Poisson + logistic regression).
6. Secure founder decision on Ethiopian data provider.
