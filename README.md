# DataSage V2

AI-powered enterprise analytics platform. Ask questions in plain English — Groq determines intent, Pandas computes every number.

Inspired by [Julius AI](https://julius.ai) with a deterministic, hallucination-free execution model.

## Features

- **Any CSV upload** (sign in required) + **demo dataset** for guests
- **Google OAuth + JWT** authentication
- **PostgreSQL** persistence (SQLite for local dev)
- **Chat memory** — follow-up questions with conversation context
- **Drag-and-drop** CSV upload anywhere on the workspace
- **Explainable analytics** — answer, logic, calculations, charts
- **Docker** deployment ready (Render + Vercel)

## Quick Start (Local)

### 1. Backend

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Edit .env — add GROQ_API_KEY, GOOGLE_CLIENT_ID, JWT_SECRET
py run.py
```

API: **http://localhost:8000** · Docs: **http://localhost:8000/docs**

### 2. Frontend

```powershell
cd frontend
npm install
copy .env.example .env
# Add VITE_GOOGLE_CLIENT_ID (same as GOOGLE_CLIENT_ID)
npm run dev
```

App: **http://localhost:5173**

## Google OAuth Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Create **OAuth 2.0 Client ID** (Web application)
3. Authorized JavaScript origins: `http://localhost:5173`
4. Copy Client ID into:
   - `backend/.env` → `GOOGLE_CLIENT_ID`
   - `frontend/.env` → `VITE_GOOGLE_CLIENT_ID`

## Environment Variables

| Variable | Where | Description |
|----------|-------|-------------|
| `GROQ_API_KEY` | backend | Groq API key ([console.groq.com](https://console.groq.com)) |
| `GOOGLE_CLIENT_ID` | backend + frontend | Google OAuth client ID |
| `JWT_SECRET` | backend | Long random string for JWT signing |
| `DATABASE_URL` | backend | `sqlite:///./datasage.db` (dev) or PostgreSQL URL |
| `VITE_API_URL` | frontend | API base URL (empty = proxy via Vite) |

## Docker (Full Stack)

```bash
# Set env vars in .env at project root (GROQ_API_KEY, GOOGLE_CLIENT_ID, JWT_SECRET)
docker compose up --build
```

- Frontend: **http://localhost:3000**
- Backend: **http://localhost:8000**
- PostgreSQL: `localhost:5432`

## Deploy

### Render (Backend + PostgreSQL)

1. Push repo to GitHub
2. Connect to [Render](https://render.com) → New Blueprint → use `render.yaml`
3. Set `GROQ_API_KEY`, `GOOGLE_CLIENT_ID`, `CORS_ORIGINS`, `FRONTEND_URL`

### Vercel (Frontend)

1. Import `frontend/` directory
2. Set `VITE_GOOGLE_CLIENT_ID` and `VITE_API_URL` to your Render API URL
3. Update `vercel.json` rewrite destination to your API host

## Architecture

```
User → React UI → Groq (intent JSON) → Validator → Pandas → Response + Chart
                      ↑
              Chat history (PostgreSQL)
```

The LLM **never** computes numbers — only structured intent JSON.

## Example Questions

- Which category generated the highest revenue?
- What were our monthly sales trends?
- Show top 5 products by revenue
- *Follow-up:* Now break that down by region

## Tech Stack

| Layer | Stack |
|-------|-------|
| Frontend | React, TypeScript, Tailwind, Recharts, Google OAuth |
| Backend | FastAPI, SQLAlchemy, Pandas, PyJWT |
| Database | PostgreSQL (prod) / SQLite (dev) |
| AI | Groq (Llama 3.3 70B) |
