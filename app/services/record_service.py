"""
Business logic for financial records operations.
"""
from datetime import datetime, timedelta
from typing import Dict
from sqlalchemy import and_, func
from sqlalchemy.orm import Session
from app.models.models import FinancialRecord
from app.schemas.schemas import (
    FinancialRecordCreate,
    FinancialRecordUpdate,
    CategoryBreakdown,
    WeeklyTrend,
    DashboardSummary,
    CategoryBreakdownItem,
    WeeklyTrendItem,
)
from app.core.config import TransactionType


def create_record(db: Session, user_id: int, record: FinancialRecordCreate) -> FinancialRecord:
    """Create a new financial record."""
    db_record = FinancialRecord(
        user_id=user_id,
        amount=record.amount,
        description=record.description,
        category=record.category,
        transaction_type=record.transaction_type,
        transaction_date=record.transaction_date,
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


def get_record_by_id(db: Session, record_id: int, user_id: int) -> FinancialRecord:
    """Get a specific financial record."""
    return db.query(FinancialRecord).filter(
        and_(FinancialRecord.id == record_id, FinancialRecord.user_id == user_id)
    ).first()


def list_records(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    category: str = None,
    transaction_type: TransactionType = None,
    start_date: datetime = None,
    end_date: datetime = None,
) -> list[FinancialRecord]:
    """List financial records with optional filtering."""
    query = db.query(FinancialRecord).filter(FinancialRecord.user_id == user_id)

    if category:
        query = query.filter(FinancialRecord.category == category)

    if transaction_type:
        query = query.filter(FinancialRecord.transaction_type == transaction_type)

    if start_date:
        query = query.filter(FinancialRecord.transaction_date >= start_date)

    if end_date:
        query = query.filter(FinancialRecord.transaction_date <= end_date)

    return query.offset(skip).limit(limit).all()


def count_records(
    db: Session,
    user_id: int,
    category: str = None,
    transaction_type: TransactionType = None,
    start_date: datetime = None,
    end_date: datetime = None,
) -> int:
    """Count financial records with optional filtering."""
    query = db.query(func.count(FinancialRecord.id)).filter(FinancialRecord.user_id == user_id)

    if category:
        query = query.filter(FinancialRecord.category == category)

    if transaction_type:
        query = query.filter(FinancialRecord.transaction_type == transaction_type)

    if start_date:
        query = query.filter(FinancialRecord.transaction_date >= start_date)

    if end_date:
        query = query.filter(FinancialRecord.transaction_date <= end_date)

    return query.scalar() or 0


def detect_high_value_records(
    db: Session,
    user_id: int,
    threshold: float = 3.0,
) -> list[FinancialRecord]:
    """Detect unusually large transactions relative to user's average."""
    average_amount = db.query(func.avg(FinancialRecord.amount)).filter(FinancialRecord.user_id == user_id).scalar() or 0
    if average_amount <= 0:
        return []

    high_threshold = average_amount * threshold
    return (
        db.query(FinancialRecord)
        .filter(FinancialRecord.user_id == user_id, FinancialRecord.amount > high_threshold)
        .order_by(FinancialRecord.amount.desc())
        .all()
    )


def update_record(
    db: Session, record_id: int, user_id: int, record_update: FinancialRecordUpdate
) -> FinancialRecord:
    """Update a financial record."""
    db_record = get_record_by_id(db, record_id, user_id)
    if not db_record:
        raise ValueError(f"Record with ID {record_id} not found")

    if record_update.amount is not None:
        db_record.amount = record_update.amount
    if record_update.description is not None:
        db_record.description = record_update.description
    if record_update.category is not None:
        db_record.category = record_update.category
    if record_update.transaction_type is not None:
        db_record.transaction_type = record_update.transaction_type
    if record_update.transaction_date is not None:
        db_record.transaction_date = record_update.transaction_date

    db.commit()
    db.refresh(db_record)
    return db_record


def delete_record(db: Session, record_id: int, user_id: int) -> bool:
    """Delete a financial record."""
    db_record = get_record_by_id(db, record_id, user_id)
    if not db_record:
        raise ValueError(f"Record with ID {record_id} not found")

    db.delete(db_record)
    db.commit()
    return True


def get_category_breakdown(
    db: Session,
    user_id: int,
    start_date: datetime = None,
    end_date: datetime = None,
) -> Dict[str, CategoryBreakdownItem]:
    """
    Get financial breakdown by category as dictionary.
    
    Returns dict mapping category name to income/expense/net totals.
    """
    query = db.query(
        FinancialRecord.category,
        func.sum(
            func.case((FinancialRecord.transaction_type == TransactionType.INCOME, FinancialRecord.amount), else_=0)
        ).label("income"),
        func.sum(
            func.case((FinancialRecord.transaction_type == TransactionType.EXPENSE, FinancialRecord.amount), else_=0)
        ).label("expense"),
    ).filter(FinancialRecord.user_id == user_id)

    if start_date:
        query = query.filter(FinancialRecord.transaction_date >= start_date)
    if end_date:
        query = query.filter(FinancialRecord.transaction_date <= end_date)

    results = query.group_by(FinancialRecord.category).all()

    breakdown = {}
    for category, income, expense in results:
        income = income or 0.0
        expense = expense or 0.0
        breakdown[category] = CategoryBreakdownItem(
            income=income,
            expense=expense,
            net=income - expense,
        )
    
    return breakdown


def get_weekly_trends(
    db: Session,
    user_id: int,
    weeks: int = 12,
) -> list[WeeklyTrendItem]:
    """
    Get weekly income/expense trends as structured list.
    
    Returns list of weekly aggregated data for the last N weeks.
    """
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(weeks=weeks)

    # For SQLite compatibility, use strftime for date grouping
    query = db.query(
        func.strftime('%Y-%W', FinancialRecord.transaction_date).label("week_key"),
        func.min(func.date(FinancialRecord.transaction_date)).label("week_date"),
        func.sum(
            func.case((FinancialRecord.transaction_type == TransactionType.INCOME, FinancialRecord.amount), else_=0)
        ).label("income"),
        func.sum(
            func.case((FinancialRecord.transaction_type == TransactionType.EXPENSE, FinancialRecord.amount), else_=0)
        ).label("expense"),
    ).filter(
        and_(
            FinancialRecord.user_id == user_id,
            FinancialRecord.transaction_date >= start_date,
            FinancialRecord.transaction_date <= end_date,
        )
    ).group_by(
        func.strftime('%Y-%W', FinancialRecord.transaction_date)
    ).order_by("week_key")

    results = query.all()

    trends = []
    for week_key, week_date, income, expense in results:
        income = income or 0.0
        expense = expense or 0.0
        # Format date as YYYY-MM-DD string
        date_str = week_date.strftime("%Y-%m-%d") if week_date else ""
        trends.append(
            WeeklyTrendItem(
                date=date_str,
                income=income,
                expense=expense,
                net=income - expense,
            )
        )

    return trends


def get_dashboard_summary(db: Session, user_id: int) -> DashboardSummary:
    """Get dashboard summary."""
    result = db.query(
        func.sum(
            func.case((FinancialRecord.transaction_type == TransactionType.INCOME, FinancialRecord.amount), else_=0)
        ).label("income"),
        func.sum(
            func.case((FinancialRecord.transaction_type == TransactionType.EXPENSE, FinancialRecord.amount), else_=0)
        ).label("expense"),
        func.count(FinancialRecord.id).label("count"),
    ).filter(FinancialRecord.user_id == user_id).first()

    total_income = result.income or 0.0
    total_expense = result.expense or 0.0

    return DashboardSummary(
        total_income=total_income,
        total_expense=total_expense,
        net_balance=total_income - total_expense,
        transaction_count=result.count or 0,
    )
