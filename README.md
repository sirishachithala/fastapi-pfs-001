# PFS-001: Production REST API & Full Stack Task Manager

FastAPI backend and browser UI built with SQLAlchemy ORM, SQLite persistence, relational CRUD endpoints, salted PBKDF2 authentication, HMAC-SHA256 signed Bearer tokens, input validation, automated tests, and GitHub Actions CI.

## Live Deployment
- Web App UI (Task Manager): https:fastapi-pfs-001./onrender.com/app
- Interactive Docs (Swagger UI): https:fastapi-pfs-001./onrender.com/docs
- API Base URL: https:fastapi-pfs-001./onrender.com

## Endpoints
- `GET /` — API health message
- `GET /app` — Interactive Full Stack Task Manager UI (`static/index.html`)
- `POST /auth/register`, `POST /auth/login` — Account registration and Bearer token login
- `GET /users/`, `POST /users/`, `PUT /users/{user_id}`, `DELETE /users/{user_id}` — User CRUD
- `GET /tasks/` — List tasks with `?owner_id=`, `?completed=`, `?q=`, `?limit=`, and `?offset=`
- `POST /tasks/`, `PUT /tasks/{task_id}`, `DELETE /tasks/{task_id}` — Protected task CRUD with non-empty title validation (`Authorization: Bearer <token>`)

## Run Locally & Test
python -m uvicorn main:app --reload
python -m unittest test_main.py -v
