from contextlib import asynccontextmanager
from datetime import date

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import SessionLocal, engine
from models import Base, FinancialRecord, RecordType, Role, User
from routers import auth, dashboard, records, users
from security import hash_password


def seed_database() -> None:
    db = SessionLocal()
    try:
        if db.query(User).count() > 0:
            return

        users_seed = [
            User(
                username="admin",
                email="admin@finance.com",
                hashed_password=hash_password("admin123"),
                role=Role.admin,
            ),
            User(
                username="analyst",
                email="analyst@finance.com",
                hashed_password=hash_password("analyst123"),
                role=Role.analyst,
            ),
            User(
                username="viewer",
                email="viewer@finance.com",
                hashed_password=hash_password("viewer123"),
                role=Role.viewer,
            ),
        ]
        db.add_all(users_seed)
        db.commit()

        for user in users_seed:
            db.refresh(user)

        admin_id = users_seed[0].id
        records_seed = [
            FinancialRecord(
                amount=50000,
                record_type=RecordType.income,
                category="Salary",
                record_date=date(2024, 1, 5),
                notes="Monthly salary",
                created_by_id=admin_id,
            ),
            FinancialRecord(
                amount=1200,
                record_type=RecordType.expense,
                category="Rent",
                record_date=date(2024, 1, 10),
                notes="Office rent",
                created_by_id=admin_id,
            ),
            FinancialRecord(
                amount=500,
                record_type=RecordType.expense,
                category="Utilities",
                record_date=date(2024, 1, 15),
                notes="Electricity and internet",
                created_by_id=admin_id,
            ),
            FinancialRecord(
                amount=8000,
                record_type=RecordType.income,
                category="Consulting",
                record_date=date(2024, 2, 3),
                notes="Client project",
                created_by_id=admin_id,
            ),
            FinancialRecord(
                amount=300,
                record_type=RecordType.expense,
                category="Office Supplies",
                record_date=date(2024, 2, 10),
                notes="Stationery",
                created_by_id=admin_id,
            ),
            FinancialRecord(
                amount=50000,
                record_type=RecordType.income,
                category="Salary",
                record_date=date(2024, 2, 5),
                notes="Monthly salary",
                created_by_id=admin_id,
            ),
            FinancialRecord(
                amount=1200,
                record_type=RecordType.expense,
                category="Rent",
                record_date=date(2024, 2, 10),
                notes="Office rent",
                created_by_id=admin_id,
            ),
            FinancialRecord(
                amount=650,
                record_type=RecordType.expense,
                category="Travel",
                record_date=date(2024, 3, 1),
                notes="Client visit",
                created_by_id=admin_id,
            ),
            FinancialRecord(
                amount=50000,
                record_type=RecordType.income,
                category="Salary",
                record_date=date(2024, 3, 5),
                notes="Monthly salary",
                created_by_id=admin_id,
            ),
            FinancialRecord(
                amount=2500,
                record_type=RecordType.income,
                category="Freelance",
                record_date=date(2024, 3, 20),
                notes="Side project",
                created_by_id=admin_id,
            ),
        ]
        db.add_all(records_seed)
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_database()
    yield


app = FastAPI(
    title="Finance Data Processing & Access Control API",
    description=(
        "A backend system for managing financial records with role-based access control.\n\n"
        "**Roles:**\n"
        "- `viewer` can view records and dashboard summary\n"
        "- `analyst` has viewer permissions plus advanced insights and weekly trends\n"
        "- `admin` has full access to create, update, and delete records and users\n\n"
        "**Quick start:** Login at `/auth/login` with the seeded admin account:\n"
        "`username: admin` | `password: admin123`"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(records.router)
app.include_router(dashboard.router)


@app.get("/", tags=["Health"])
def root():
    return {
        "status": "running",
        "docs": "/docs",
        "message": "Finance Backend API is live. Visit /docs for interactive API documentation.",
    }
