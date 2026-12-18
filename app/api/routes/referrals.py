from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db import get_db
from app.dependencies import get_current_user
from app.models.entities import User, Referral
from app.schemas.api import ReferralCreate, ReferralResponse

router=APIRouter(prefix="/referrals",tags=["referrals"])
@router.post("",response_model=ReferralResponse,status_code=status.HTTP_201_CREATED)
def create_referral(payload:ReferralCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    referral=Referral(partner_id=user.id,destination_url=str(payload.destination_url),campaign=payload.campaign)
    db.add(referral); db.commit(); db.refresh(referral)
    return referral
@router.get("",response_model=list[ReferralResponse])
def list_referrals(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return db.query(Referral).filter(Referral.partner_id==user.id).order_by(Referral.created_at.desc()).all()
@router.post("/{code}/click")
def record_click(code:str,db:Session=Depends(get_db)):
    referral=db.query(Referral).filter(Referral.code==code).first()
    if not referral: raise HTTPException(status_code=404,detail="Referral code not found")
    referral.clicks+=1; db.commit()
    return {"referral_code":code,"clicks":referral.clicks,"destination_url":referral.destination_url}
