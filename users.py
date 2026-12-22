from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base, UserDB

Base.metadata.create_all(bind=engine)

router = APIRouter(prefix="/users", tags=["Users"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class UserCreate(BaseModel):
    name: str
    role: str

# 1. అందరి యూజర్లను చూడటానికి (GET)
@router.get("/")
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(UserDB).all()
    return {"total": len(users), "users": users}

# 2. కొత్త యూజర్ ని యాడ్ చేయడానికి (POST)
@router.post("/")
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    new_user = UserDB(name=user.name, role=user.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "Saved permanently to Database!", "user": new_user}

# 3. ఉన్న యూజర్ డీటెయిల్స్ మార్చడానికి (PUT - Update)
@router.put("/{user_id}")
def update_user(user_id: int, updated_data: UserCreate, db: Session = Depends(get_db)):
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.name = updated_data.name
    user.role = updated_data.role
    db.commit()
    db.refresh(user)
    return {"message": "User updated successfully!", "user": user}

# 4. యూజర్ ని డిలీట్ చేయడానికి (DELETE)
@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"message": f"User with ID {user_id} deleted successfully!"}
