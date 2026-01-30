from pydantic import BaseModel, Field, EmailStr
from datetime import date
from typing import Optional

class OrderRecord(BaseModel):
    order_id: str
    customer_id: str
    date: date
    amount: float = Field(..., ge=0)

class AdRecord(BaseModel):
    ad_id: str
    date: date
    cost: float = Field(..., ge=0)
    platform: str

class CustomerRecord(BaseModel):
    customer_id: str
    email: EmailStr
    name: str
