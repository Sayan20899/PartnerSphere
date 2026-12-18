import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, ForeignKey, Numeric, Boolean, Integer, Text, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base

def utcnow(): return datetime.now(timezone.utc)

class User(Base):
    __tablename__="users"
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=lambda:str(uuid.uuid4()))
    name: Mapped[str]=mapped_column(String(160))
    email: Mapped[str]=mapped_column(String(255),unique=True,index=True)
    password_hash: Mapped[str]=mapped_column(String(255))
    role: Mapped[str]=mapped_column(String(20),default="partner")
    is_active: Mapped[bool]=mapped_column(Boolean,default=True)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
    referrals=relationship("Referral",back_populates="partner")

class Referral(Base):
    __tablename__="referrals"
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=lambda:str(uuid.uuid4()))
    code: Mapped[str]=mapped_column(String(16),unique=True,index=True,default=lambda:uuid.uuid4().hex[:10])
    partner_id: Mapped[str]=mapped_column(ForeignKey("users.id"),index=True)
    destination_url: Mapped[str]=mapped_column(String(2048))
    campaign: Mapped[str|None]=mapped_column(String(120),nullable=True)
    clicks: Mapped[int]=mapped_column(Integer,default=0)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
    partner=relationship("User",back_populates="referrals")

class Booking(Base):
    __tablename__="bookings"
    __table_args__=(UniqueConstraint("idempotency_key",name="uq_booking_idempotency"),)
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=lambda:str(uuid.uuid4()))
    partner_id: Mapped[str]=mapped_column(ForeignKey("users.id"),index=True)
    referral_id: Mapped[str]=mapped_column(ForeignKey("referrals.id"),index=True)
    booking_reference: Mapped[str]=mapped_column(String(100),unique=True,index=True)
    idempotency_key: Mapped[str]=mapped_column(String(120))
    gross_amount: Mapped[float]=mapped_column(Numeric(12,2))
    currency: Mapped[str]=mapped_column(String(3),default="USD")
    status: Mapped[str]=mapped_column(String(30),default="confirmed")
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)

class OutboxEvent(Base):
    __tablename__="outbox_events"
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=lambda:str(uuid.uuid4()))
    aggregate_type: Mapped[str]=mapped_column(String(80))
    aggregate_id: Mapped[str]=mapped_column(String(36),index=True)
    event_type: Mapped[str]=mapped_column(String(120),index=True)
    payload: Mapped[str]=mapped_column(Text)
    published: Mapped[bool]=mapped_column(Boolean,default=False,index=True)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)

class CommissionLedger(Base):
    __tablename__="commission_ledger"
    __table_args__=(UniqueConstraint("booking_id","entry_type",name="uq_commission_booking_entry"),
                    Index("ix_commission_partner_created","partner_id","created_at"))
    id: Mapped[str]=mapped_column(String(36),primary_key=True,default=lambda:str(uuid.uuid4()))
    booking_id: Mapped[str]=mapped_column(ForeignKey("bookings.id"),index=True)
    partner_id: Mapped[str]=mapped_column(ForeignKey("users.id"),index=True)
    entry_type: Mapped[str]=mapped_column(String(30),default="commission")
    amount: Mapped[float]=mapped_column(Numeric(12,2))
    currency: Mapped[str]=mapped_column(String(3))
    description: Mapped[str]=mapped_column(String(255))
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
