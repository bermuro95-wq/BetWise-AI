# Installation Guide (Windows 11)

## Prerequisites
1. Install Python 3.11 or 3.12 from https://www.python.org/downloads/ (check "Add to PATH")
2. Install Node.js 18+ LTS from https://nodejs.org/
3. (Optional) Docker Desktop
4. (Optional) Expo Go on your phone

## Steps
1. Extract `BetWise-AI.zip`
2. Open folder in VS Code: `code BetWise-AI`
3. Copy environment file: `copy .env.example .env`
4. Run setup: `.\scripts\setup.ps1`
5. Start: `.\scripts\start.ps1`

## Manual API
```
cd services\api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Manual Web
```
cd apps\web
npm install
npm run dev
```

## Mobile
```
cd apps\mobile
npm install
npx expo start
```
On a physical device, set `EXPO_PUBLIC_API_URL` to your PC's LAN IP (e.g. `http://192.168.1.10:8000`).

## Troubleshooting
- **API cannot find data**: Ensure `data/processed/matches/matches.csv` exists relative to the monorepo root.
- **CORS errors**: API allows localhost:3000 by default.
- **Port in use**: Run `.\scripts\stop.ps1` or change ports.
