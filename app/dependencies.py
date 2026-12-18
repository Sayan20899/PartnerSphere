from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db import get_db
from app.core.security import decode_access_token
from app.models.entities import User

oauth2_scheme=OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")
def get_current_user(token: str=Depends(oauth2_scheme),db: Session=Depends(get_db)):
    subject=decode_access_token(token)
    if not subject: raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid or expired access token")
    user=db.query(User).filter(User.id==subject,User.is_active.is_(True)).first()
    if not user: raise HTTPException(status_code=401,detail="User not found or inactive")
    return user
