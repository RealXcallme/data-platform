# Deployment Guide

## Development

```bash
# Backend
cd backend
pip install -r requirements.txt
python manage.py runserver

# Frontend
cd frontend
npm install
npm run dev
```

## Production

```bash
# Prepare
cp .env.example .env.production
# Edit: SECRET_KEY, ALLOWED_HOSTS, CORS_ALLOWED_ORIGINS

# Deploy
docker compose -f docker-compose.production.yml up --build -d

# Verify
curl http://localhost/health/
curl http://localhost/api/v1/datasources/
```

## Production Services

| Service | Port | Image |
|---------|------|-------|
| Nginx | 80 | nginx:alpine |
| Frontend | 80 (internal) | node:20 → nginx:alpine (build) |
| Backend | 8000 (internal) | python:3.11-slim + gunicorn |
| PostgreSQL | 5432 (internal) | postgres:14 |
| Redis | 6379 (internal) | redis:6.2-alpine |

## Monitoring Stack

```bash
docker compose -f docker-compose.monitoring.yml up -d
```

| Service | Port |
|---------|------|
| Prometheus | 9090 |
| Grafana | 3000 |

## Environment Variables

```
DJANGO_SETTINGS_MODULE=config.settings.production
SECRET_KEY=             (required)
ALLOWED_HOSTS=          (domain list)
CORS_ALLOWED_ORIGINS=   (frontend origin)
POSTGRES_DB/USER/PASSWORD/HOST/PORT
REDIS_HOST/PORT
```

## CI/CD Pipeline

```
GitHub Actions (.github/workflows/ci.yml):
  Backend:   pip install → check → migrate → pytest
  Frontend:  npm ci → npm run build
  Docker:    docker compose build
```

## Docker Compose Files

| File | Purpose |
|------|---------|
| `docker-compose.yml` | Development (Django runserver + mock) |
| `docker-compose.dev.yml` | Dev override (mock enabled) |
| `docker-compose.production.yml` | Production (gunicorn + nginx) |
| `docker-compose.monitoring.yml` | Prometheus + Grafana |
