"""
Pydantic schemas for request/response validation.
"""
from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, EmailStr, Field, field_validator
from app.core.config import UserRole, TransactionType


# ============================================================================
# USER SCHEMAS
# ============================================================================

class UserBase(BaseModel):
    """Base user schema."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr

    @field_validator("username", "email", mode="before")
    def strip_user_text(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value


class UserCreate(UserBase):
    """User creation schema."""
    password: str = Field(..., min_length=6)
    role: UserRole = UserRole.VIEWER


class UserUpdate(BaseModel):
    """User update schema."""
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """User response schema."""
    id: int
    role: UserRole
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# FINANCIAL RECORD SCHEMAS
# ============================================================================

class FinancialRecordBase(BaseModel):
    """Base financial record schema."""
    amount: float = Field(..., gt=0)
    description: Optional[str] = Field(None, max_length=500)
    category: str = Field(..., min_length=2, max_length=50)
    transaction_type: TransactionType
    transaction_date: datetime

    @field_validator("description", "category", mode="before")
    def strip_record_text(cls, value: Optional[str]) -> Optional[str]:
        if isinstance(value, str):
            return value.strip()
        return value


class FinancialRecordCreate(FinancialRecordBase):
    """Financial record creation schema."""
    pass


class FinancialRecordUpdate(BaseModel):
    """Financial record update schema."""
    amount: Optional[float] = Field(None, gt=0)
    description: Optional[str] = None
    category: Optional[str] = None
    transaction_type: Optional[TransactionType] = None
    transaction_date: Optional[datetime] = None


class FinancialRecordResponse(FinancialRecordBase):
    """Financial record response schema."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# DASHBOARD SCHEMAS
# ============================================================================

class CategoryBreakdownItem(BaseModel):
    """Single category breakdown item."""
    income: float
    expense: float
    net: float


class WeeklyTrendItem(BaseModel):
    """Weekly trend data."""
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    income: float
    expense: float
    net: float


class DashboardSummary(BaseModel):
    """Dashboard summary metrics."""
    total_income: float
    total_expense: float
    net_balance: float
    transaction_count: int


class DashboardResponse(BaseModel):
    """Complete dashboard response with aggregated data."""
    total_income: float = Field(..., description="Sum of all income transactions")
    total_expense: float = Field(..., description="Sum of all expense transactions")
    net_balance: float = Field(..., description="total_income - total_expense")
    category_breakdown: Dict[str, CategoryBreakdownItem] = Field(
        ..., description="Income/expense breakdown by category"
    )
    weekly_trends: List[WeeklyTrendItem] = Field(
        ..., description="Weekly aggregated trends (last 12 weeks)"
    )


# Legacy schemas for backwards compatibility
class CategoryBreakdown(BaseModel):
    """Category breakdown schema (legacy)."""
    category: str
    total_income: float
    total_expense: float
    net: float


class WeeklyTrend(BaseModel):
    """Weekly trend schema (legacy)."""
    week_start: datetime
    income: float
    expense: float
    net: float
