from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, validator
from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import Session
from auth import get_current_user
from database import Base, SessionLocal, UserDB, engine

class TaskDB(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    completed = Column(Boolean, default=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

Base.metadata.create_all(bind=engine)

router = APIRouter(prefix="/tasks", tags=["Tasks"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class TaskCreate(BaseModel):
    title: str
    owner_id: int
    completed: bool = False

@router.get("/")
def get_all_tasks(
    owner_id: Optional[int] = None,
    completed: Optional[bool] = None,
    q: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(TaskDB)
    if owner_id is not None:
        query = query.filter(TaskDB.owner_id == owner_id)
    if completed is not None:
        query = query.filter(TaskDB.completed == completed)
    if q:
        query = query.filter(TaskDB.title.ilike(f"%{q}%"))
    total = query.count()
    tasks = query.offset(offset).limit(limit).all()
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "tasks": tasks,
    }

@router.post("/")
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    owner = db.query(UserDB).filter(UserDB.id == task.owner_id).first()
    if not owner:
        raise HTTPException(status_code=404, detail="Owner user not found")
    new_task = TaskDB(
        title=task.title,
        completed=task.completed,
        owner_id=task.owner_id,
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return {
        "message": "Task created!",
        "created_by": current_user,
        "task": new_task,
    }

@router.put("/{task_id}")
def update_task(
    task_id: int,
    data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    owner = db.query(UserDB).filter(UserDB.id == data.owner_id).first()
    if not owner:
        raise HTTPException(status_code=404, detail="Owner user not found")
    task.title = data.title
    task.completed = data.completed
    task.owner_id = data.owner_id
    db.commit()
    db.refresh(task)
    return {
        "message": "Task updated!",
        "updated_by": current_user,
        "task": task,
    }

@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user),
):
    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return {
        "message": f"Task with ID {task_id} deleted!",
        "deleted_by": current_user,
    }
class TaskCreate(BaseModel):
    title: str
    owner_id: int
    completed: bool = False

    @validator("title")
    def title_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Task title cannot be empty")
        return cleaned

