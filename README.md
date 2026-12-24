# PFS-001: Production REST API with FastAPI

FastAPI backend built with SQLAlchemy ORM, SQLite persistence, CRUD endpoints, and salted PBKDF2 authentication with HMAC-signed tokens.

## Live Deployment
- API Base URL: https://fastapi-pfs-001.onrender.com
- Interactive Docs (Swagger UI): https://fastapi-pfs-001.onrender.com/docs

## Endpoints
- `GET /` — API health message
- `GET /users/`, `POST /users/`, `PUT /users/{user_id}`, `DELETE /users/{user_id}` — User CRUD
- `POST /auth/register`, `POST /auth/login` — Account registration and token login

## Run Locally
python -m uvicorn main:app --reload
