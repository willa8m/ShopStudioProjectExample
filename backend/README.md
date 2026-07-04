# Makedonsky Studio Backend

FastAPI backend for the storefront contract in `../README.md`.

## Stack

- FastAPI
- PostgreSQL + SQLAlchemy + Alembic
- JWT access token + httpOnly refresh cookie
- SQLAdmin at `/admin`
- Redis, Celery, RabbitMQ
- Nginx reverse proxy
- Prometheus metrics at `/api/v1/internal/metrics`
- Pytest, Ruff, Mypy, pre-commit

## Run

```bash
cd backend
cp .env.example .env
docker compose up --build
```

API: `http://localhost:8080/api/v1`

Demo admin:

- email: `hello@makedonsky.studio`
- password: `StrongPassword123!`

If you want Nginx to serve the React app, build frontend first from the repository root:

```bash
npm install
npm run build
```
