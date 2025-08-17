from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from auth import (
    get_current_user, create_access_token, get_password_hash,
    authenticate_user, ACCESS_TOKEN_EXPIRE_MINUTES, get_user
)
from database import get_db
from models import User
from schemas import UserCreate, Token, TodoCreate, TodoResponse
from crud import create_todo, get_todos, get_todo, update_todo, delete_todo
from datetime import timedelta
from typing import List

router = APIRouter()

@router.post("/signup", response_model=Token)
def signup(user_create: UserCreate, db: Session = Depends(get_db)):
    user = get_user(db, user_create.username)
    if user:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = get_password_hash(user_create.password)
    new_user = User(username=user_create.username, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    access_token = create_access_token(
        data={"sub": new_user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/todos/", response_model=TodoResponse)
def create(todo: TodoCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return create_todo(db, todo, current_user.id)

@router.get("/todos/", response_model=List[TodoResponse])
def read_all(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_todos(db, current_user.id)

@router.get("/todos/{todo_id}", response_model=TodoResponse)
def read(todo_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    todo_item = get_todo(db, todo_id, current_user.id)
    if not todo_item:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo_item

@router.put("/todos/{todo_id}", response_model=TodoResponse)
def update(todo_id: int, todo: TodoCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    todo_item = update_todo(db, todo_id, todo, current_user.id)
    if not todo_item:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo_item

@router.delete("/todos/{todo_id}", status_code=204)
def delete(todo_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    success = delete_todo(db, todo_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Todo not found")
    return None
