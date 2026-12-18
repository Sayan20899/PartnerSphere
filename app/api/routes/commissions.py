from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.dependencies import get_current_user
from app.models.entities import User, CommissionLedger
from app.schemas.api import CommissionResponse

router=APIRouter(prefix="/commissions",tags=["commissions"])
@router.get("",response_model=list[CommissionResponse])
def list_commissions(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return db.query(CommissionLedger).filter(CommissionLedger.partner_id==user.id).order_by(CommissionLedger.created_at.desc()).all()
