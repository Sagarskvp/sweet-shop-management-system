from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from .database import Base, engine, SessionLocal
from .models import User
from .schemas import UserCreate
from .auth import pwd, create_token
from .sweets import router as sweets_router

app = FastAPI()   # 👈 THIS LINE IS REQUIRED

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/api/auth/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    u = User(username=user.username, password=pwd.hash(user.password))
    db.add(u)
    db.commit()
    return {"message": "User registered"}


@app.post("/api/auth/login")
def login(user: UserCreate, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.username == user.username).first()
    if not u or not pwd.verify(user.password, u.password):
        return {"error": "Invalid credentials"}
    return {"token": create_token(u.username)}


app.include_router(sweets_router)
