from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from pydantic import BaseModel,EmailStr
from backend.database import get_db
from backend.models import User
router = APIRouter(prefix="/auth", tags=["Authentication"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password:str
class UserLogin(BaseModel):
    email:EmailStr
    password:str
@router.post("/register")
def register(data:UserRegister,db:Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="email already registered")
    user = User(
        name=data.name,
        email=data.email,
        password=pwd_context.hash(data.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return{ "message": "Registration successfull",
            "user_id":user.id
    }

@router.post("/login")
def login(data:UserLogin,db:Session = Depends(get_db)):
    user =db.query(User).filter(User.email == data.email).first()
    if not user or not pwd_context.verify(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return{
            "message": " Login successfull",
            "user_id": user.id,
            "name": user.name
        }

