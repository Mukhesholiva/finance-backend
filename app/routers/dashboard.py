from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.schemas.dashboard import (
    DashboardSummary, CategoryTotal, MonthlyTrend
)
from app.schemas.financial_record import FinancialRecordResponse
from app.services.dashboard_service import DashboardService
from app.dependencies import get_current_active_user, require_analyst_or_admin

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get complete dashboard summary.
    Accessible to all authenticated users.
    """
    dashboard_service = DashboardService(db)
    return dashboard_service.get_summary()


@router.get("/totals/income")
async def get_total_income(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get total income."""
    dashboard_service = DashboardService(db)
    return {"total_income": dashboard_service.get_total_income()}


@router.get("/totals/expenses")
async def get_total_expenses(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get total expenses."""
    dashboard_service = DashboardService(db)
    return {"total_expenses": dashboard_service.get_total_expenses()}


@router.get("/totals/balance")
async def get_net_balance(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get net balance (income - expenses)."""
    dashboard_service = DashboardService(db)
    return {"net_balance": dashboard_service.get_net_balance()}


@router.get("/categories", response_model=List[CategoryTotal])
async def get_category_breakdown(
    current_user: User = Depends(require_analyst_or_admin),
    db: Session = Depends(get_db)
):
    """
    Get totals by category.
    Accessible to Analyst and Admin roles.
    """
    dashboard_service = DashboardService(db)
    return dashboard_service.get_category_totals()


@router.get("/trends", response_model=List[MonthlyTrend])
async def get_monthly_trends(
    months: int = 6,
    current_user: User = Depends(require_analyst_or_admin),
    db: Session = Depends(get_db)
):
    """
    Get monthly income/expense trends.
    Accessible to Analyst and Admin roles.
    """
    dashboard_service = DashboardService(db)
    return dashboard_service.get_monthly_trends(months=months)


@router.get("/recent", response_model=List[FinancialRecordResponse])
async def get_recent_activity(
    limit: int = 10,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get recent financial activity.
    Accessible to all authenticated users.
    """
    dashboard_service = DashboardService(db)
    records = dashboard_service.get_recent_activity(limit=limit)
    return [FinancialRecordResponse.model_validate(r) for r in records]
