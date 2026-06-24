from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from models import Role, RecordType


# ──────────────────────────────────────────────
# AUTH
# ──────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


# ──────────────────────────────────────────────
# USER
# ──────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: Role = Role.viewer


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    role: Optional[Role] = None
    is_active: Optional[bool] = None


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: Role
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# FINANCIAL RECORD
# ──────────────────────────────────────────────

class RecordCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Must be a positive number")
    record_type: RecordType
    category: str = Field(..., min_length=1, max_length=100)
    record_date: date
    notes: Optional[str] = None


class RecordUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    record_type: Optional[RecordType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    record_date: Optional[date] = None
    notes: Optional[str] = None


class RecordOut(BaseModel):
    id: int
    amount: float
    record_type: RecordType
    category: str
    record_date: date
    notes: Optional[str]
    is_deleted: bool
    created_at: datetime
    updated_at: datetime
    created_by_id: Optional[int]

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# DASHBOARD SUMMARY
# ──────────────────────────────────────────────

class CategoryTotal(BaseModel):
    category: str
    total: float


class MonthlyTrend(BaseModel):
    month: str          # e.g. "2024-03"
    income: float
    expense: float
    net: float


class DashboardSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_balance: float
    category_totals: List[CategoryTotal]
    recent_records: List[RecordOut]
    monthly_trends: List[MonthlyTrend]
