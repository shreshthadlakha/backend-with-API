from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_
from sqlalchemy.orm import Session

from database import get_db
from dependencies import require_admin, require_viewer
from models import FinancialRecord, RecordType, User
from schemas import RecordCreate, RecordOut, RecordUpdate

router = APIRouter(prefix="/records", tags=["Financial Records"])


def _get_record_or_404(record_id: int, db: Session) -> FinancialRecord:
    record = db.query(FinancialRecord).filter(
        FinancialRecord.id == record_id,
        FinancialRecord.is_deleted == False,
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    return record


@router.post(
    "/",
    response_model=RecordOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a financial record (Admin only)",
)
def create_record(
    payload: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    record = FinancialRecord(**payload.model_dump(), created_by_id=current_user.id)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get(
    "/",
    response_model=List[RecordOut],
    summary="List records with optional filters (Viewer, Analyst, Admin)",
)
def list_records(
    record_type: Optional[RecordType] = Query(None, description="Filter by income or expense"),
    category: Optional[str] = Query(None, description="Filter by category name"),
    start_date: Optional[date] = Query(None, description="Filter records from this date"),
    end_date: Optional[date] = Query(None, description="Filter records up to this date"),
    skip: int = Query(0, ge=0, description="Pagination offset"),
    limit: int = Query(20, ge=1, le=100, description="Max records to return"),
    db: Session = Depends(get_db),
    _: User = Depends(require_viewer),
):
    filters = [FinancialRecord.is_deleted == False]

    if record_type:
        filters.append(FinancialRecord.record_type == record_type)
    if category:
        filters.append(FinancialRecord.category.ilike(f"%{category}%"))
    if start_date:
        filters.append(FinancialRecord.record_date >= start_date)
    if end_date:
        filters.append(FinancialRecord.record_date <= end_date)

    return (
        db.query(FinancialRecord)
        .filter(and_(*filters))
        .order_by(FinancialRecord.record_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get(
    "/{record_id}",
    response_model=RecordOut,
    summary="Get a single record (Viewer, Analyst, Admin)",
)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_viewer),
):
    return _get_record_or_404(record_id, db)


@router.patch(
    "/{record_id}",
    response_model=RecordOut,
    summary="Update a record (Admin only)",
)
def update_record(
    record_id: int,
    payload: RecordUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    record = _get_record_or_404(record_id, db)
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(record, field, value)

    db.commit()
    db.refresh(record)
    return record


@router.delete(
    "/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Soft-delete a record (Admin only)",
)
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    record = _get_record_or_404(record_id, db)
    record.is_deleted = True
    db.commit()

