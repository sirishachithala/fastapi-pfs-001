import base64
import hashlib
import hmac
import json
import os
import time
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine

SECRET_KEY = os.environ.get("APP_SECRET_KEY", "dev-secret-change-me")


class AccountDB(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)


Base.metadata.create_all(bind=engine)

router = APIRouter(prefix="/auth", tags=["Auth"])
bearer_scheme = HTTPBearer(auto_error=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000
    ).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    salt, expected = stored.split("$", 1)
    actual = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000
    ).hex()
    return hmac.compare_digest(actual, expected)


def create_token(email: str) -> str:
    payload = {"sub": email, "exp": int(time.time()) + 3600}
    encoded = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()
    sig = hmac.new(
        SECRET_KEY.encode(), encoded.encode(), hashlib.sha256
    ).hexdigest()
    return f"{encoded}.{sig}"


def verify_token(token: str) -> str:
    try:
        encoded, sig = token.split(".", 1)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid token format")
    expected = hmac.new(
        SECRET_KEY.encode(), encoded.encode(), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(sig, expected):
        raise HTTPException(status_code=401, detail="Invalid token signature")
    payload = json.loads(base64.urlsafe_b64decode(encoded.encode()).decode())
    if payload.get("exp", 0) < int(time.time()):
        raise HTTPException(status_code=401, detail="Token expired")
    return payload["sub"]


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    if not credentials:
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    return verify_token(credentials.credentials)


class AuthRequest(BaseModel):
    email: str
    password: str


@router.post("/register")
def register(data: AuthRequest, db: Session = Depends(get_db)):
    existing = db.query(AccountDB).filter(AccountDB.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    account = AccountDB(
        email=data.email,
        password_hash=hash_password(data.password),
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return {"message": "Account registered!", "id": account.id, "email": account.email}


@router.post("/login")
def login(data: AuthRequest, db: Session = Depends(get_db)):
    account = db.query(AccountDB).filter(AccountDB.email == data.email).first()
    if not account or not verify_password(data.password, account.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"access_token": create_token(account.email), "token_type": "bearer"}
