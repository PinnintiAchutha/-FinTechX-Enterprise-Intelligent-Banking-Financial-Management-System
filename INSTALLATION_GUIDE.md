# Installation Guide – FinTechX

## Prerequisites
- Python 3.12+
- Node.js 20+ & npm 10+
- Optional for containerized deployment: Docker & Docker Compose, PostgreSQL 16, Redis 7

## 1. Local Development Setup (Zero External Dependencies)

### Backend
```bash
cd backend
python -m pip install -r requirements-dev.txt
python manage.py migrate
python manage.py train_ml_models
python manage.py seed_demo_data
python manage.py runserver 0.0.0.0:8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` and click any of the quick-fill simulated role buttons on the Login page (`FinTechX@2026!`).

## 2. Docker Compose Setup (PostgreSQL + Redis + Celery + Nginx)
```bash
cp .env.example .env
docker compose up --build
```
- Frontend UI: `http://localhost:3000`
- Backend API & OpenAPI Docs: `http://localhost:8000/api/docs/`
