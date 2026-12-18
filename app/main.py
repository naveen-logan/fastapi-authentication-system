from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db, engine, Base
from app import models
from app.routers import auth, users, admin, twofa, google_auth
from starlette.middleware.sessions import SessionMiddleware
from app.config import settings


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Auth Project")

# Register routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(twofa.router)
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)
app.include_router(google_auth.router)

@app.get("/")
def home():
    return {"message": "Hello FastAPI"}

@app.get("/db-test")
def db_test(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"database": "connected"}