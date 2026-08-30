from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class DonationCreate(BaseModel):
    full_amount: int = Field(..., gt=0)
    comment: Optional[str] = None


class DonationDB(BaseModel):
    id: int
    full_amount: int
    comment: Optional[str]
    create_date: datetime

    class Config:
        from_attributes = True


class DonationFullInfoDB(BaseModel):
    id: int
    user_id: int
    full_amount: int
    comment: Optional[str]
    create_date: datetime
    invested_amount: int
    fully_invested: bool
    close_date: Optional[datetime] = None

    class Config:
        from_attributes = True
