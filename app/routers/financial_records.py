from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models.user import User, UserRole
from app.models.financial_record import RecordType
from app.schemas.financial_record import (
    FinancialRecordCreate, FinancialRecordUpdate,
    FinancialRecordResponse, FinancialRecordFilter
)
from app.services.financial_record_service import FinancialRecordService
from app.dependencies import (
    get_current_active_user, require_admin, require_analyst_or_admin
)

router = APIRouter(prefix="/api/records", tags=["Financial Records"])


@router.get("/", response_model=List[FinancialRecordResponse])
async def list_records(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    record_type: Optional[RecordType] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    List financial records with filtering.
    All authenticated users can view records.
    """
    record_service = FinancialRecordService(db)

    filters = FinancialRecordFilter(
        record_type=record_type,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_amount=min_amount,
        max_amount=max_amount
    )

    return record_service.get_all(skip=skip, limit=limit, filters=filters)


@router.get("/{record_id}", response_model=FinancialRecordResponse)
async def get_record(
    record_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific financial record."""
    record_service = FinancialRecordService(db)
    record = record_service.get_by_id(record_id)

    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found"
        )

    return record


@router.post("/", response_model=FinancialRecordResponse, status_code=status.HTTP_201_CREATED)
async def create_record(
    record_data: FinancialRecordCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Create a new financial record.
    Only Admin can create records.
    """
    record_service = FinancialRecordService(db)
    return record_service.create(record_data, current_user.id)


@router.put("/{record_id}", response_model=FinancialRecordResponse)
async def update_record(
    record_id: int,
    record_data: FinancialRecordUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Update a financial record.
    Only Admin can update records.
    """
    record_service = FinancialRecordService(db)

    record = record_service.get_by_id(record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found"
        )

    updated_record = record_service.update(record_id, record_data)
    return updated_record


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_record(
    record_id: int,
    permanent: bool = Query(False, description="Permanently delete (vs soft delete)"),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Delete a financial record.
    Only Admin can delete records.
    Soft delete by default, use permanent=true for hard delete.
    """
    record_service = FinancialRecordService(db)

    record = record_service.get_by_id(record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found"
        )

    record_service.delete(record_id, soft=not permanent)


@router.get("/user/my-records", response_model=List[FinancialRecordResponse])
async def get_my_records(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get records created by the current user."""
    record_service = FinancialRecordService(db)
    return record_service.get_by_user(current_user.id, skip=skip, limit=limit)
