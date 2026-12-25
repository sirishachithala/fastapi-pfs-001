from fastapi import FastAPI
import auth
import tasks
import users

app = FastAPI(title="PFS-001 Production REST API")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tasks.router)

@app.get("/")
def home():
    return {"message": "Welcome to Sirisha's Production REST API!"}
