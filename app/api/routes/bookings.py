import json
from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session
from app.db import get_db
from app.dependencies import get_current_user
from app.models.entities import User, Referral, Booking, OutboxEvent
from app.schemas.api import BookingCreate, BookingResponse

router=APIRouter(prefix="/bookings",tags=["bookings"])
@router.post("",response_model=BookingResponse,status_code=status.HTTP_201_CREATED)
def create_booking(payload:BookingCreate,idempotency_key:str=Header(alias="Idempotency-Key",min_length=8,max_length=120),
                   db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    existing=db.query(Booking).filter(Booking.idempotency_key==idempotency_key).first()
    if existing:
        if existing.partner_id!=user.id: raise HTTPException(status_code=409,detail="Idempotency key already used")
        return existing
    referral=db.query(Referral).filter(Referral.code==payload.referral_code,Referral.partner_id==user.id).first()
    if not referral: raise HTTPException(status_code=404,detail="Referral code not found for this partner")
    if db.query(Booking).filter(Booking.booking_reference==payload.booking_reference).first():
        raise HTTPException(status_code=409,detail="Booking reference already exists")
    booking=Booking(partner_id=user.id,referral_id=referral.id,booking_reference=payload.booking_reference,
                    idempotency_key=idempotency_key,gross_amount=payload.gross_amount,
                    currency=payload.currency.upper(),status="confirmed")
    db.add(booking); db.flush()
    event=OutboxEvent(aggregate_type="booking",aggregate_id=booking.id,event_type="booking.confirmed",payload="{}")
    db.add(event); db.flush()
    event.payload=json.dumps({"event_id":event.id,"booking_id":booking.id,"partner_id":user.id,
                              "gross_amount":float(payload.gross_amount),"currency":payload.currency.upper()})
    db.commit(); db.refresh(booking)
    return booking
