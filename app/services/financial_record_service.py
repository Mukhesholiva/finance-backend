from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional, List
from datetime import datetime
from app.models.financial_record import FinancialRecord, RecordType
from app.schemas.financial_record import (
    FinancialRecordCreate, FinancialRecordUpdate, FinancialRecordFilter
)


class FinancialRecordService:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, record_id: int) -> Optional[FinancialRecord]:
        """Get record by ID (excluding soft deleted)."""
        return self.db.query(FinancialRecord).filter(
            FinancialRecord.id == record_id,
            FinancialRecord.is_deleted == 0
        ).first()

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[FinancialRecordFilter] = None
    ) -> List[FinancialRecord]:
        """Get all records with pagination and filtering."""
        query = self.db.query(FinancialRecord).filter(
            FinancialRecord.is_deleted == 0
        )

        if filters:
            if filters.record_type:
                query = query.filter(FinancialRecord.record_type == filters.record_type)
            if filters.category:
                query = query.filter(FinancialRecord.category.ilike(f"%{filters.category}%"))
            if filters.start_date:
                query = query.filter(FinancialRecord.date >= filters.start_date)
            if filters.end_date:
                query = query.filter(FinancialRecord.date <= filters.end_date)
            if filters.min_amount:
                query = query.filter(FinancialRecord.amount >= filters.min_amount)
            if filters.max_amount:
                query = query.filter(FinancialRecord.amount <= filters.max_amount)

        return query.order_by(FinancialRecord.date.desc()).offset(skip).limit(limit).all()

    def get_by_user(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[FinancialRecord]:
        """Get records created by a specific user."""
        return self.db.query(FinancialRecord).filter(
            FinancialRecord.created_by == user_id,
            FinancialRecord.is_deleted == 0
        ).order_by(FinancialRecord.date.desc()).offset(skip).limit(limit).all()

    def create(self, record_data: FinancialRecordCreate, user_id: int) -> FinancialRecord:
        """Create a new financial record."""
        db_record = FinancialRecord(
            amount=record_data.amount,
            record_type=record_data.record_type,
            category=record_data.category,
            description=record_data.description,
            date=record_data.date,
            created_by=user_id
        )
        self.db.add(db_record)
        self.db.commit()
        self.db.refresh(db_record)
        return db_record

    def update(
        self,
        record_id: int,
        record_data: FinancialRecordUpdate
    ) -> Optional[FinancialRecord]:
        """Update a financial record."""
        db_record = self.get_by_id(record_id)
        if not db_record:
            return None

        update_data = record_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_record, field, value)

        self.db.commit()
        self.db.refresh(db_record)
        return db_record

    def delete(self, record_id: int, soft: bool = True) -> bool:
        """Delete a financial record (soft delete by default)."""
        db_record = self.get_by_id(record_id)
        if not db_record:
            return False

        if soft:
            db_record.is_deleted = 1
            self.db.commit()
        else:
            self.db.delete(db_record)
            self.db.commit()
        return True

    def count_all(self) -> int:
        """Count all non-deleted records."""
        return self.db.query(FinancialRecord).filter(
            FinancialRecord.is_deleted == 0
        ).count()
