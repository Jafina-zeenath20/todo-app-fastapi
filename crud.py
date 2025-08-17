from sqlalchemy.orm import Session
from models import Todo
from schemas import TodoCreate

def create_todo(db: Session, todo: TodoCreate, user_id: int):
    todo_item = Todo(**todo.dict(), owner_id=user_id)
    db.add(todo_item)
    db.commit()
    db.refresh(todo_item)
    return todo_item

def get_todos(db: Session, user_id: int):
    return db.query(Todo).filter(Todo.owner_id == user_id).all()

def get_todo(db: Session, todo_id: int, user_id: int):
    return db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == user_id).first()

def update_todo(db: Session, todo_id: int, todo: TodoCreate, user_id: int):
    todo_item = get_todo(db, todo_id, user_id)
    if not todo_item:
        return None
    todo_item.title = todo.title
    todo_item.description = todo.description
    db.commit()
    db.refresh(todo_item)
    return todo_item

def delete_todo(db: Session, todo_id: int, user_id: int):
    todo_item = get_todo(db, todo_id, user_id)
    if not todo_item:
        return False
    db.delete(todo_item)
    db.commit()
    return True

