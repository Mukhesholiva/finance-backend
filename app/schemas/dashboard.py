from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.schemas.financial_record import FinancialRecordResponse


class CategoryTotal(BaseModel):
    category: str
    total: float
    count: int


class MonthlyTrend(BaseModel):
    month: str  # Format: YYYY-MM
    income: float
    expense: float
    net: float


class RecentActivity(BaseModel):
    records: List[FinancialRecordResponse]


class DashboardSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_balance: float
    total_records: int
    category_totals: List[CategoryTotal]
    monthly_trends: List[MonthlyTrend]
    recent_activity: List[FinancialRecordResponse]
