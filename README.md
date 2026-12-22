# PFS-001: Production REST API with FastAPI

FastAPI backend built with SQLAlchemy ORM, SQLite persistence, CRUD endpoints, and salted PBKDF2 authentication with HMAC-signed tokens.

## Endpoints
- `GET /` — API health message
- `GET /users/`, `POST /users/`, `PUT /users/{user_id}`, `DELETE /users/{user_id}` — User CRUD
- `POST /auth/register`, `POST /auth/login` — Account registration and token login

## Run Locally
python -m uvicorn main:app --reload
