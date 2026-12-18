from pydantic import BaseModel, EmailStr, Field, HttpUrl, ConfigDict

class RegisterRequest(BaseModel):
    name: str=Field(min_length=2,max_length=160)
    email: EmailStr
    password: str=Field(min_length=10,max_length=72)
class TokenResponse(BaseModel):
    access_token: str
    token_type: str="bearer"
class ReferralCreate(BaseModel):
    destination_url: HttpUrl
    campaign: str|None=Field(default=None,max_length=120)
class ReferralResponse(BaseModel):
    id: str
    code: str
    destination_url: str
    campaign: str|None
    clicks: int
    model_config=ConfigDict(from_attributes=True)
class BookingCreate(BaseModel):
    referral_code: str=Field(min_length=4,max_length=16)
    booking_reference: str=Field(min_length=3,max_length=100)
    gross_amount: float=Field(gt=0,le=10000000)
    currency: str=Field(default="USD",min_length=3,max_length=3)
class BookingResponse(BaseModel):
    id: str
    booking_reference: str
    status: str
    gross_amount: float
    currency: str
    model_config=ConfigDict(from_attributes=True)
class CommissionResponse(BaseModel):
    id: str
    booking_id: str
    entry_type: str
    amount: float
    currency: str
    description: str
    model_config=ConfigDict(from_attributes=True)
