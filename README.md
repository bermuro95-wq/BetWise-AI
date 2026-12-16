<div align="center">

# ⚽ BetWise AI

### **AI-Powered Football Analytics & Prediction Platform**

**Founded for Ethiopia 🇪🇹 · Built for international football audiences 🌍**

[![Next.js](https://img.shields.io/badge/Next.js-14-black?logo=nextdotjs)](https://nextjs.org/)
[![React Native](https://img.shields.io/badge/React%20Native-Expo-blue?logo=expo)](https://expo.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-ready-4169E1?logo=postgresql)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-Proprietary-red)](#-license)

**BetWise AI** is an informational football intelligence platform. It combines historical match data, statistical analysis, and machine learning to estimate match outcome probabilities and deliver transparent, evidence-based insights.

> [!IMPORTANT]
> **BetWise AI is analytics-only.** This platform does **not** offer betting, deposits, withdrawals, wallets, or guaranteed predictions. Every prediction is a probability estimate — never a promise.

</div>

---

## 📑 Table of Contents

- [✨ Why BetWise AI](#-why-betwise-ai)
- [🚀 Current Status (MVP Foundation)](#-current-status-mvp-foundation)
- [🧩 Tech Stack](#-tech-stack)
- [⚡ Quick Start (Windows 11 + VS Code)](#-quick-start-windows-11--vs-code)
- [🐳 Docker Quick Start (Optional)](#-docker-quick-start-optional)
- [🗂️ Project Structure](#️-project-structure)
- [🔌 API Overview](#-api-overview)
- [🤖 Machine Learning](#-machine-learning)
- [⚙️ Environment Variables](#️-environment-variables)
- [✅ What Works Today vs What Needs More](#-what-works-today-vs-what-needs-more)
- [🗺️ Roadmap](#️-roadmap)
- [📊 Data & Attribution](#-data--attribution)
- [🔐 License](#-license)
- [💬 Support](#-support)

---

## ✨ Why BetWise AI

| 🎯 Feature | 💡 Description |
|---|---|
| 🧮 **Transparent predictions** | Every probability is explainable — no black boxes, no hype |
| 📈 **Real data foundation** | 11,740 real matches (2015–2026) from football-data.co.uk |
| 🕒 **Leakage-free features** | Chronological form & head-to-head construction |
| 🧠 **ML-ready pipeline** | Logistic Regression + Poisson-inspired goal model |
| 🌐 **Web + Mobile** | Next.js 14 dashboard and Expo React Native app |
| 🐍 **Modern API** | FastAPI + Pydantic with interactive OpenAPI docs |
| 🇪🇹 **Built for Ethiopia** | Ethiopian Premier League integration planned |
| 🛡️ **Responsible by design** | Analytics only — no betting, wallets, or deposits |

---

## 🚀 Current Status (MVP Foundation)

| Area | Status |
|------|--------|
| 📚 Historical match data | **11,740 real matches** (2015–2026) from football-data.co.uk |
| 🧬 Team form + H2H features | Built (chronological, no leakage) |
| ⚡ FastAPI backend | Working endpoints + OpenAPI docs |
| 📐 Baseline prediction | Transparent statistical baseline (`baseline-v0.1`) |
| 🖥️ Next.js web app | Functional dashboard consuming the API |
| 📱 Expo mobile | Project skeleton ready |
| 🗄️ PostgreSQL schema | Designed (SQL migration included) |
| 🤖 Trained ML models | Baseline only — real Poisson/Logistic training script included |
| 🇪🇹 Ethiopian league data | Not yet available (requires paid provider) |
| 🔐 Authentication | Architecture ready; simple JWT skeleton present |

---

## 🧩 Tech Stack

```text
┌──────────────────────────────────────────────────────────────┐
│  Web       Next.js 14 · React · TypeScript · Tailwind CSS    │
│  Mobile    React Native · Expo (TypeScript)                  │
│  API       Python 3.11+ · FastAPI · Pydantic                 │
│  Data/ML   Pandas · NumPy · scikit-learn                     │
│  Database  PostgreSQL (schema ready) · CSV-backed MVP store  │
│  Tooling   Docker Compose (optional) · PowerShell scripts    │
└──────────────────────────────────────────────────────────────┘
