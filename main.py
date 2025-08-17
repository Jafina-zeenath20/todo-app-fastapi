from fastapi import FastAPI
from database import Base, engine
from routers import todos, users

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(users.router)
app.include_router(todos.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to your TODO API! Visit /docs for documentation."}
