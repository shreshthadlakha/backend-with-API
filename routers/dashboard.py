from collections import defaultdict
from datetime import date, timedelta
from typing import Optional, cast

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Query as SAQuery, Session

from database import get_db
from dependencies import require_analyst, require_viewer
from models import FinancialRecord, RecordType, User
from schemas import CategoryTotal, DashboardSummary, MonthlyTrend, RecordOut

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _active_records(db: Session) -> SAQuery[FinancialRecord]:
    """Return query for non-deleted records."""
    return db.query(FinancialRecord).filter(FinancialRecord.is_deleted == False)


@router.get(
    "/summary",
    response_model=DashboardSummary,
    summary="Full dashboard summary (Viewer, Analyst, Admin)",
)
def get_summary(
    db: Session = Depends(get_db),
    _: User = Depends(require_viewer),
):
    records: list[FinancialRecord] = list(_active_records(db).all())

    total_income = sum(r.amount for r in records if r.record_type == RecordType.income)
    total_expenses = sum(r.amount for r in records if r.record_type == RecordType.expense)

    cat_map: dict[str, float] = defaultdict(float)
    for r in records:
        sign = 1 if r.record_type == RecordType.income else -1
        cat_map[r.category] += sign * r.amount
    category_totals = [CategoryTotal(category=k, total=round(v, 2)) for k, v in cat_map.items()]

    recent: list[FinancialRecord] = list(
        _active_records(db).order_by(FinancialRecord.record_date.desc()).limit(10).all()
    )
    recent_records: list[RecordOut] = [RecordOut.model_validate(record) for record in recent]

    monthly: dict[str, dict[str, float]] = defaultdict(
        lambda: {"income": 0.0, "expense": 0.0}
    )
    for r in records:
        month_key = r.record_date.strftime("%Y-%m")
        monthly[month_key][r.record_type.value] += r.amount

    monthly_trends = [
        MonthlyTrend(
            month=month,
            income=round(values["income"], 2),
            expense=round(values["expense"], 2),
            net=round(values["income"] - values["expense"], 2),
        )
        for month, values in sorted(monthly.items())
    ]

    return DashboardSummary(
        total_income=round(total_income, 2),
        total_expenses=round(total_expenses, 2),
        net_balance=round(total_income - total_expenses, 2),
        category_totals=category_totals,
        recent_records=recent_records,
        monthly_trends=monthly_trends,
    )


@router.get(
    "/insights",
    summary="Advanced insights - income vs expense breakdown (Analyst, Admin)",
)
def get_insights(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    _: User = Depends(require_analyst),
):
    query = _active_records(db)
    if start_date:
        query = query.filter(FinancialRecord.record_date >= start_date)
    if end_date:
        query = query.filter(FinancialRecord.record_date <= end_date)

    records: list[FinancialRecord] = list(query.all())

    income_by_cat: dict[str, float] = defaultdict(float)
    expense_by_cat: dict[str, float] = defaultdict(float)

    for r in records:
        if r.record_type == RecordType.income:
            income_by_cat[r.category] += r.amount
        else:
            expense_by_cat[r.category] += r.amount

    all_categories = set(income_by_cat) | set(expense_by_cat)

    breakdown = [
        {
            "category": category,
            "income": round(income_by_cat.get(category, 0), 2),
            "expense": round(expense_by_cat.get(category, 0), 2),
            "net": round(income_by_cat.get(category, 0) - expense_by_cat.get(category, 0), 2),
        }
        for category in sorted(all_categories)
    ]

    total_income = round(sum(income_by_cat.values()), 2)
    total_expenses = round(sum(expense_by_cat.values()), 2)

    return {
        "period": {
            "from": str(start_date) if start_date else "all time",
            "to": str(end_date) if end_date else "all time",
        },
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_balance": round(total_income - total_expenses, 2),
        "category_breakdown": breakdown,
    }


@router.get(
    "/trends/weekly",
    summary="Weekly income vs expense for the last 8 weeks (Analyst, Admin)",
)
def get_weekly_trends(
    db: Session = Depends(get_db),
    _: User = Depends(require_analyst),
):
    today = date.today()
    eight_weeks_ago = today - timedelta(weeks=8)

    records: list[FinancialRecord] = list(
        _active_records(db).filter(FinancialRecord.record_date >= eight_weeks_ago).all()
    )

    weekly: dict[str, dict[str, float]] = defaultdict(
        lambda: {"income": 0.0, "expense": 0.0}
    )
    for r in records:
        record: FinancialRecord = cast(FinancialRecord, r)
        record_date: date = cast(date, record.record_date)
        week_key = record_date.strftime("%G-W%V")
        weekly[week_key][record.record_type.value] += record.amount

    return [
        {
            "week": week,
            "income": round(values["income"], 2),
            "expense": round(values["expense"], 2),
            "net": round(values["income"] - values["expense"], 2),
        }
        for week, values in sorted(weekly.items())
    ]
