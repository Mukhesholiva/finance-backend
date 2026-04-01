from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List
from datetime import datetime, timedelta
from app.models.financial_record import FinancialRecord, RecordType
from app.schemas.dashboard import (
    DashboardSummary, CategoryTotal, MonthlyTrend
)
from app.schemas.financial_record import FinancialRecordResponse


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def get_total_income(self) -> float:
        """Get total income amount."""
        result = self.db.query(func.sum(FinancialRecord.amount)).filter(
            FinancialRecord.record_type == RecordType.INCOME,
            FinancialRecord.is_deleted == 0
        ).scalar()
        return result or 0.0

    def get_total_expenses(self) -> float:
        """Get total expenses amount."""
        result = self.db.query(func.sum(FinancialRecord.amount)).filter(
            FinancialRecord.record_type == RecordType.EXPENSE,
            FinancialRecord.is_deleted == 0
        ).scalar()
        return result or 0.0

    def get_net_balance(self) -> float:
        """Get net balance (income - expenses)."""
        return self.get_total_income() - self.get_total_expenses()

    def get_category_totals(self) -> List[CategoryTotal]:
        """Get totals grouped by category."""
        results = self.db.query(
            FinancialRecord.category,
            func.sum(FinancialRecord.amount).label('total'),
            func.count(FinancialRecord.id).label('count')
        ).filter(
            FinancialRecord.is_deleted == 0
        ).group_by(FinancialRecord.category).all()

        return [
            CategoryTotal(category=r[0], total=r[1], count=r[2])
            for r in results
        ]

    def get_monthly_trends(self, months: int = 6) -> List[MonthlyTrend]:
        """Get monthly income/expense trends for the last N months."""
        trends = []
        today = datetime.utcnow()

        for i in range(months - 1, -1, -1):
            # Calculate the start of each month
            target_date = today - timedelta(days=i * 30)
            year = target_date.year
            month = target_date.month
            month_str = f"{year}-{month:02d}"

            # Get income for the month
            income = self.db.query(func.sum(FinancialRecord.amount)).filter(
                FinancialRecord.record_type == RecordType.INCOME,
                FinancialRecord.is_deleted == 0,
                extract('year', FinancialRecord.date) == year,
                extract('month', FinancialRecord.date) == month
            ).scalar() or 0.0

            # Get expenses for the month
            expense = self.db.query(func.sum(FinancialRecord.amount)).filter(
                FinancialRecord.record_type == RecordType.EXPENSE,
                FinancialRecord.is_deleted == 0,
                extract('year', FinancialRecord.date) == year,
                extract('month', FinancialRecord.date) == month
            ).scalar() or 0.0

            trends.append(MonthlyTrend(
                month=month_str,
                income=income,
                expense=expense,
                net=income - expense
            ))

        return trends

    def get_recent_activity(self, limit: int = 10) -> List[FinancialRecord]:
        """Get recent financial records."""
        return self.db.query(FinancialRecord).filter(
            FinancialRecord.is_deleted == 0
        ).order_by(FinancialRecord.created_at.desc()).limit(limit).all()

    def get_summary(self) -> DashboardSummary:
        """Get complete dashboard summary."""
        total_records = self.db.query(FinancialRecord).filter(
            FinancialRecord.is_deleted == 0
        ).count()

        recent_records = self.get_recent_activity(10)
        recent_activity = [
            FinancialRecordResponse.model_validate(r) for r in recent_records
        ]

        return DashboardSummary(
            total_income=self.get_total_income(),
            total_expenses=self.get_total_expenses(),
            net_balance=self.get_net_balance(),
            total_records=total_records,
            category_totals=self.get_category_totals(),
            monthly_trends=self.get_monthly_trends(),
            recent_activity=recent_activity
        )
