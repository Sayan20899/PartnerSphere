from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.entities import User
from app.schemas.api import RegisterRequest, TokenResponse
from app.core.security import hash_password, verify_password, create_access_token

router=APIRouter(prefix="/auth",tags=["authentication"])
@router.post("/register",status_code=status.HTTP_201_CREATED)
def register(payload:RegisterRequest,db:Session=Depends(get_db)):
    email=payload.email.lower()
    if db.query(User).filter(User.email==email).first():
        raise HTTPException(status_code=409,detail="An account with this email already exists")
    user=User(name=payload.name,email=email,password_hash=hash_password(payload.password),role="partner")
    db.add(user); db.commit(); db.refresh(user)
    return {"id":user.id,"name":user.name,"email":user.email,"role":user.role}
@router.post("/token",response_model=TokenResponse)
def login(form:OAuth2PasswordRequestForm=Depends(),db:Session=Depends(get_db)):
    user=db.query(User).filter(User.email==form.username.lower()).first()
    if not user or not verify_password(form.password,user.password_hash):
        raise HTTPException(status_code=401,detail="Incorrect email or password")
    if not user.is_active: raise HTTPException(status_code=403,detail="Account is inactive")
    return TokenResponse(access_token=create_access_token(user.id))
