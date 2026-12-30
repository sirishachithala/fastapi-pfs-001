from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import SessionLocal, UserDB
from tasks import TaskDB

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

@router.get("/")
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(UserDB).all()
    return {"total": len(users), "users": users}

@router.post("/")
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    new_user = UserDB(name=user.name, role=user.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User created!", "user": new_user}

@router.put("/{user_id}")
def update_user(user_id: int, data: UserCreate, db: Session = Depends(get_db)):
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.name = data.name
    user.role = data.role
    db.commit()
    db.refresh(user)
    return {"message": "User updated!", "user": user}

@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    deleted_tasks = (
        db.query(TaskDB)
        .filter(TaskDB.owner_id == user_id)
        .delete(synchronize_session=False)
    )
    db.delete(user)
    db.commit()
    return {
        "message": f"User with ID {user_id} deleted!",
        "deleted_tasks": deleted_tasks,
    }
