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

</div>

---

## 📑 Table of Contents

| Section | Description | Link |
| :--- | :--- | :--- |
| **💬 Introduction** | Welcome & platform mission | [![Quick Hello](https://img.shields.io/badge/Quick_Hello-2563EB?style=for-the-badge&logo=readme&logoColor=white)](#-a-quick-hello) |
| **✨ Vision** | Why BetWise AI exists | [![Why BetWise](https://img.shields.io/badge/Why_BetWise-7C3AED?style=for-the-badge&logo=target&logoColor=white)](#-why-betwise-ai-exists) |
| **🚀 Status** | MVP foundation & metrics | [![MVP Status](https://img.shields.io/badge/MVP_Foundation-059669?style=for-the-badge&logo=statuspage&logoColor=white)](#-current-status-mvp-foundation) |
| **🧩 Architecture** | Tech stack & layers | [![Tech Stack](https://img.shields.io/badge/Tech_Stack-0EA5E9?style=for-the-badge&logo=stackshare&logoColor=white)](#-tech-stack) |
| **⚡ Setup** | Windows 11 + VS Code guide | [![Quick Start](https://img.shields.io/badge/Quick_Start-F59E0B?style=for-the-badge&logo=visualstudiocode&logoColor=white)](#-quick-start-windows-11--vs-code) |
| **🐳 Containers** | Docker Compose setup | [![Docker](https://img.shields.io/badge/Docker_Start-2496ED?style=for-the-badge&logo=docker&logoColor=white)](#-docker-quick-start-optional) |
| **🗂️ Repository** | Monorepo folder map | [![Structure](https://img.shields.io/badge/Project_Structure-64748B?style=for-the-badge&logo=files&logoColor=white)](#️-project-structure) |
| **🔌 Endpoints** | REST API & OpenAPI docs | [![API Docs](https://img.shields.io/badge/API_Overview-10B981?style=for-the-badge&logo=fastapi&logoColor=white)](#-api-overview) |
| **🤖 ML Engine** | Models & training pipeline | [![ML Engine](https://img.shields.io/badge/Machine_Learning-EC4899?style=for-the-badge&logo=scikitlearn&logoColor=white)](#-machine-learning) |
| **⚙️ Config** | Environment variables | [![Env Vars](https://img.shields.io/badge/Environment_Vars-475569?style=for-the-badge&logo=gnubash&logoColor=white)](#️-environment-variables) |
| **✅ Capabilities** | Working vs Planned features | [![Capabilities](https://img.shields.io/badge/What_Works-16A34A?style=for-the-badge&logo=checkmarx&logoColor=white)](#-what-works-today-vs-what-needs-more) |
| **🗺️ Roadmap** | Upcoming milestones | [![Roadmap](https://img.shields.io/badge/Roadmap-B91C1C?style=for-the-badge&logo=roadmapdotsh&logoColor=white)](#️-roadmap) |
| **📊 Data** | Sources & attribution | [![Attribution](https://img.shields.io/badge/Data_Sources-9333EA?style=for-the-badge&logo=databricks&logoColor=white)](#-data--attribution) |
| **🔐 Legal** | Code & data licensing | [![License](https://img.shields.io/badge/License-Proprietary-DC2626?style=for-the-badge&logo=open-source-initiative&logoColor=white)](#-license) |
| **💬 Help** | Support & contribution | [![Support](https://img.shields.io/badge/Support-0284C7?style=for-the-badge&logo=github&logoColor=white)](#-support) |

---

## 💬 A Quick Hello

Welcome to **BetWise AI** — a football intelligence platform that believes predictions should be **transparent, honest, and backed by real data**, not hype.

We started this project with a simple idea: football fans in Ethiopia and around the world deserve analytics they can actually understand. Not vague "AI says so" answers. Not black-box models. Not false promises of guaranteed wins. Just clear, evidence-based probability estimates built on years of real match data.

BetWise AI reads historical results, studies team form, looks at head-to-head records, and runs statistical models to estimate match outcome probabilities. Every number you see can be traced back to its source. Every prediction is versioned. Every confidence level is earned.

> [!IMPORTANT]
> **BetWise AI is analytics-only.** This platform does **not** offer betting, deposits, withdrawals, wallets, or guaranteed predictions. We don't take your money, we don't hold your funds, and we never promise outcomes. Every prediction is a probability estimate — never a promise. Please use this platform responsibly.

---

## ✨ Why BetWise AI Exists

Let's be honest about something. Most football prediction apps today fall into one of two camps: they either throw around buzzwords like "neural networks" and "deep learning" without showing you anything real, or they quietly push you toward betting sites while pretending to be neutral analytics tools.

We wanted to build something different.

BetWise AI is an **informational football intelligence platform**. That means we focus on giving you clear, honest, statistical insight into matches — and nothing else. No betting integration. No wallet. No deposits. No withdrawals. No "guaranteed win" nonsense. Just data, models, and probabilities you can actually read and reason about.

Here's what makes the platform stand out:

| 🎯 Feature | 💡 What it means for you |
|---|---|
| 🧮 **Transparent predictions** | Every probability is explainable. You can see which features drove the number — no black boxes, no mystery math. |
| 📈 **Real data foundation** | We're working with **11,740 real matches** (2015–2026) sourced from football-data.co.uk. Not synthetic data. Not scraped guesses. Real results. |
| 🕒 **Leakage-free features** | Team form and head-to-head stats are built chronologically, so the model never accidentally "sees the future." This is a common mistake in sports ML, and we've been careful to avoid it. |
| 🧠 **ML-ready pipeline** | The project ships with a working training script using Logistic Regression for 1X2 outcomes and a simple Poisson-inspired goals baseline. It's a starting point, not a finished product — and we say so openly. |
| 🌐 **Web + Mobile** | A Next.js 14 dashboard for the browser and an Expo React Native app for mobile. Both consume the same API. |
| 🐍 **Modern API** | FastAPI with Pydantic models and interactive OpenAPI documentation. If you've used FastAPI before, you'll feel at home. |
| 🇪🇹 **Built for Ethiopia** | Ethiopian Premier League integration is planned. We know local league data is harder to get — we're being upfront about that instead of pretending it's already there. |
| 🛡️ **Responsible by design** | Analytics only. No betting, no wallets, no deposits. This isn't a feature we bolted on — it's the whole point. |

We're early. We're honest about what works and what doesn't. And we'd rather show you a small, real foundation than a big, fake one.

---

## 🚀 Current Status (MVP Foundation)

This project is at the **MVP foundation stage**. That means the core architecture is in place, the data pipeline works, and you can run the whole thing locally today. But it's not a finished product — and we want to be clear about that.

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

A few honest notes on the table above:

- **"Baseline only"** for ML models means we've built the training pipeline and can produce predictions, but we haven't yet tuned, calibrated, or validated models at production quality. That's on the roadmap.
- **"Project skeleton ready"** for mobile means the Expo project structure exists and can be started, but the screens are placeholders. Web is further along.
- **"Not yet available"** for Ethiopian league data means exactly that. We're not going to fake it. When we have a paid data provider lined up, we'll integrate it and update this table.

---

## 🧩 Tech Stack

We picked tools that are modern, well-documented, and pleasant to work with. Nothing exotic, nothing bleeding-edge for the sake of it.

```text
┌──────────────────────────────────────────────────────────────┐
│  Web       Next.js 14 · React · TypeScript · Tailwind CSS    │
│  Mobile    React Native · Expo (TypeScript)                  │
│  API       Python 3.11+ · FastAPI · Pydantic                 │
│  Data/ML   Pandas · NumPy · scikit-learn                     │
│  Database  PostgreSQL (schema ready) · CSV-backed MVP store  │
│  Tooling   Docker Compose (optional) · PowerShell scripts    │
└──────────────────────────────────────────────────────────────┘
