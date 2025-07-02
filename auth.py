from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from db_config import get_db
from models import User
from passlib.context import CryptContext

auth_router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- Request schema ---
class UserAuth(BaseModel):
    username: str
    password: str

@auth_router.post("/register")
def register_user(credentials: UserAuth, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == credentials.username).first()
    if existing:
        raise HTTPException(status_code=409, detail="Username already exists")

    hashed_password = pwd_context.hash(credentials.password)
    user = User(username=credentials.username, hashed_password=hashed_password)
    db.add(user)
    db.commit()
    return {"message": f"User '{credentials.username}' registered successfully!"}

@auth_router.post("/login")
def login_user(credentials: UserAuth, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == credentials.username).first()
    if not user or not pwd_context.verify(credentials.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"message": "Login successful!"}
