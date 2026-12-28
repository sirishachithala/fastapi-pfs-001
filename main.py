from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import auth
import tasks
import users

app = FastAPI(title="PFS-001 Production REST API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tasks.router)

@app.get("/")
def home():
    return {"message": "Welcome to Sirisha's Production REST API!"}

@app.get("/app")
def frontend_app():
    return FileResponse("static/index.html")
