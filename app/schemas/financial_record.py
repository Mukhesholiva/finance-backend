from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.financial_record import RecordType


class FinancialRecordCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Amount must be positive")
    record_type: RecordType
    category: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    date: datetime


class FinancialRecordUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    record_type: Optional[RecordType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    date: Optional[datetime] = None


class FinancialRecordResponse(BaseModel):
    id: int
    amount: float
    record_type: RecordType
    category: str
    description: Optional[str]
    date: datetime
    created_by: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FinancialRecordFilter(BaseModel):
    record_type: Optional[RecordType] = None
    category: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None
