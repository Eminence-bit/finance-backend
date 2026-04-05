"""
Financial Records API endpoints with RBAC enforcement.
"""
from datetime import datetime
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import TransactionType
from app.core.security import get_current_user, require_analyst, require_admin
from app.core.errors import NotFoundError, ValidationError
from app.models.models import User
from app.schemas.schemas import (
    FinancialRecordCreate,
    FinancialRecordResponse,
    FinancialRecordUpdate,
    DashboardResponse,
)
from app.services import record_service

router = APIRouter(prefix="/api/v1/records", tags=["records"])


@router.post("/", response_model=FinancialRecordResponse, status_code=status.HTTP_201_CREATED)
def create_record(
    record: FinancialRecordCreate,
    current_user: User = Depends(require_analyst()),
    db: Session = Depends(get_db),
):
    """Create a new financial record (ANALYST and above)."""
    try:
        return record_service.create_record(db, current_user.id, record)
    except ValueError as e:
        raise ValidationError(str(e))


@router.get("/{record_id}", response_model=FinancialRecordResponse)
def get_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific financial record (authenticated users only)."""
    record = record_service.get_record_by_id(db, record_id, current_user.id)
    if not record:
        raise NotFoundError("Record", record_id)
    return record


@router.get("/")
def list_records(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    category: str = Query(None, description="Filter by category"),
    transaction_type: TransactionType = Query(None, description="Filter by income or expense"),
    start_date: datetime = Query(None, description="Filter from date (ISO 8601)"),
    end_date: datetime = Query(None, description="Filter to date (ISO 8601)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List financial records with optional filtering.
    
    Query parameters:
    - category: Filter by category name
    - transaction_type: Filter by 'income' or 'expense'
    - start_date: Filter records from this date (inclusive)
    - end_date: Filter records to this date (inclusive)
    """
    records = record_service.list_records(
        db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        category=category,
        transaction_type=transaction_type,
        start_date=start_date,
        end_date=end_date,
    )
    total = record_service.count_records(
        db,
        user_id=current_user.id,
        category=category,
        transaction_type=transaction_type,
        start_date=start_date,
        end_date=end_date,
    )

    return {
        "data": records,
        "total": total,
        "limit": limit,
        "offset": skip,
    }


@router.get("/anomalies")
def get_anomalies(
    threshold: float = Query(3.0, ge=1.0, description="Anomaly threshold multiplier") ,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return unusually high transactions for the current user."""
    anomalies = record_service.detect_high_value_records(db, current_user.id, threshold=threshold)
    return {
        "data": anomalies,
        "threshold": threshold,
        "count": len(anomalies),
    }


@router.patch("/{record_id}", response_model=FinancialRecordResponse)
def update_record(
    record_id: int,
    record_update: FinancialRecordUpdate,
    current_user: User = Depends(require_analyst()),
    db: Session = Depends(get_db),
):
    """Update a financial record (ANALYST and above)."""
    try:
        return record_service.update_record(db, record_id, current_user.id, record_update)
    except ValueError as e:
        raise NotFoundError("Record", record_id)


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(
    record_id: int,
    current_user: User = Depends(require_admin()),
    db: Session = Depends(get_db),
):
    """Delete a financial record (ADMIN only)."""
    try:
        record_service.delete_record(db, record_id, current_user.id)
    except ValueError as e:
        raise NotFoundError("Record", record_id)


# ============================================================================
# DASHBOARD ENDPOINTS
# ============================================================================


@router.get("/dashboard/summary", response_model=DashboardResponse)
def get_dashboard(
    start_date: datetime = Query(None, description="Filter from date (ISO 8601)"),
    end_date: datetime = Query(None, description="Filter to date (ISO 8601)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get comprehensive dashboard with aggregated financial data.
    
    Returns:
    - total_income: Sum of all income transactions
    - total_expense: Sum of all expense transactions
    - net_balance: total_income - total_expense
    - category_breakdown: Dictionary mapping category names to {income, expense, net}
    - weekly_trends: List of weekly aggregated data (last 12 weeks)
    """
    summary = record_service.get_dashboard_summary(db, current_user.id)
    category_breakdown = record_service.get_category_breakdown(
        db, current_user.id, start_date=start_date, end_date=end_date
    )
    weekly_trends = record_service.get_weekly_trends(db, current_user.id)

    return DashboardResponse(
        total_income=summary.total_income,
        total_expense=summary.total_expense,
        net_balance=summary.net_balance,
        category_breakdown=category_breakdown,
        weekly_trends=weekly_trends,
    )
