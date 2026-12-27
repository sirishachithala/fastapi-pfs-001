# PFS-001: Production REST API with FastAPI

FastAPI backend built with SQLAlchemy ORM, SQLite persistence, relational CRUD endpoints, salted PBKDF2 authentication, HMAC-SHA256 signed Bearer tokens, automated tests, and GitHub Actions CI.

## Live Deployment
- API Base URL: https://onrender.com
- Interactive Docs (Swagger UI): https://onrender.com

## Endpoints
- `GET /` — API health message
- `POST /auth/register`, `POST /auth/login` — Account registration and Bearer token login
- `GET /users/`, `POST /users/`, `PUT /users/{user_id}`, `DELETE /users/{user_id}` — User CRUD
- `GET /tasks/` — List tasks (optional `?owner_id=` filter)
- `POST /tasks/`, `PUT /tasks/{task_id}`, `DELETE /tasks/{task_id}` — Protected task CRUD (`Authorization: Bearer <token>`)

## Run Locally & Test
```bash
python -m uvicorn main:app --reload
python -m unittest test_main.py -v
```
