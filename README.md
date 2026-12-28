# TaskFlow AI — Intelligent Task Management & Productivity Platform

**TaskFlow AI** is a full-stack task management application built with **React (JavaScript, HTML, CSS)**, **Python 3.11 + FastAPI**, **PostgreSQL / Supabase**, **Firebase Authentication**, and **OpenAI API** (with an explicit Demo Mode fallback when API keys are omitted).

## Project Structure

```text
taskflow-ai/
├── backend/
│   ├── app/
│   │   ├── core/          # Config, security, JWT & Firebase Admin verification
│   │   ├── database/      # SQLAlchemy engine, session, Base
│   │   ├── models/        # User & Task ORM models
│   │   ├── routes/        # Auth, Tasks, AI, Dashboard REST endpoints
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   ├── services/      # OpenAI + Demo Mode AI breakdown & summarization
│   │   └── main.py        # FastAPI app, CORS, /health
│   ├── tests/
│   │   └── test_taskflow.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/    # Layout, ProtectedRoute, TaskCard
│   │   ├── context/       # AuthContext
│   │   ├── pages/         # Login, Register, Dashboard, Tasks, Create, Edit, AI, Settings
│   │   ├── services/      # REST API client + Firebase client
│   │   ├── styles/        # Standard CSS
│   │   ├── App.js
│   │   └── App.test.js
│   ├── tests/
│   │   └── api.integration.test.js
│   ├── package.json
│   └── Dockerfile
├── database/
│   └── schema.sql         # PostgreSQL / Supabase schema + RLS policies
├── .github/workflows/ci.yml
├── docker-compose.yml
└── .env.example
```

## Quick Start (Local Development)

### 1. Environment Variables
Copy `.env.example` to `.env` and configure any optional credentials (`DATABASE_URL`, `OPENAI_API_KEY`, Firebase keys). Without external keys, TaskFlow AI runs in **Local Demo Mode** using SQLite (`taskflow_local.db`) and deterministic AI responses.

### 2. Run Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API docs: `http://localhost:8000/docs`

### 3. Run Frontend (React)
```bash
cd frontend
npm install
npm start
```
App URL: `http://localhost:3000`

### 4. Run with Docker Compose
```bash
docker compose up --build
```

## Running Tests

### Backend (`pytest`)
```bash
cd backend
pytest -v
```

### Frontend (`Jest` & `Supertest`)
```bash
cd frontend
npm test
# With backend running on http://localhost:8000:
npm run test:api
```
