# Finance Backend — FastAPI

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-blue)
![JWT](https://img.shields.io/badge/Auth-JWT-orange)
![License](https://img.shields.io/badge/License-MIT-green)

A finance data processing and access control REST API built with **FastAPI**, **SQLAlchemy 2.0**, and **Pydantic v2**. Real JWT authentication, automatic request validation, soft delete, pagination, and auto-generated Swagger documentation.

---

## What This Is

This version uses the production Python backend stack — FastAPI for routing and documentation, SQLAlchemy 2.0 with the modern `Mapped[]` type annotation style, Pydantic v2 for automatic schema validation, and JWT tokens for real authentication. It is the framework-first approach to the same problem that Codebase 1 solves with the standard library.

Built as a corrected and upgraded version of an earlier FastAPI implementation. Key fixes and upgrades applied:

- Renamed `auth.py` utility file to `security.py` to eliminate a naming collision with the auth router
- Upgraded `database.py` from legacy `declarative_base()` to SQLAlchemy 2.0's `DeclarativeBase` class pattern
- Upgraded `models.py` from old `Column()` style to modern `Mapped[]` / `mapped_column()` type-annotated style
- Fixed `routers/__init__.py` with explicit imports — the root cause of the server failing to load
- Replaced module-level `seed_database()` call with the correct FastAPI `lifespan` context manager pattern
- Fixed a critical string-literal bug in `dependencies.py` (`if not "user.is_active"` → `if not user.is_active`)
- Replaced `passlib`/`bcrypt` combination (version conflict on Python 3.12+) with direct `bcrypt` usage

---

## Features

- **JWT Authentication** — bcrypt password hashing, signed tokens, 8-hour expiry
- **Role-Based Access Control** — viewer, analyst, admin with enforced permission shortcuts
- **SQLAlchemy 2.0 ORM** — full `Mapped[]` type annotation style, type-safe and IDE-friendly
- **Pydantic v2 Validation** — automatic request validation with structured 422 error responses
- **Soft Delete** — financial records flagged rather than physically removed, audit history preserved
- **Pagination** — `skip` and `limit` query parameters on all list endpoints
- **Auto-generated Swagger UI** — interactive documentation at `/docs`
- **Auto-generated ReDoc** — alternative API reference at `/redoc`
- **lifespan Startup** — tables created and seed data inserted at the correct FastAPI lifecycle point
- **SQLite default** — single-file database, no setup required; swap to PostgreSQL by changing one line

---

## Quick Start

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
uvicorn main:app --reload
```

| URL | Description |
|-----|-------------|
| `http://localhost:8000` | Health check |
| `http://localhost:8000/docs` | Swagger UI — interactive API explorer |
| `http://localhost:8000/redoc` | ReDoc — clean reference documentation |

The database file `finance.db` is created automatically on first run and seeded with default users and sample records.

---

## Dependencies

```
fastapi==0.111.0
uvicorn==0.29.0
sqlalchemy==2.0.30
pydantic==2.7.1
pydantic-settings==2.2.1
python-jose[cryptography]==3.3.0
bcrypt==4.1.3
python-multipart==0.0.9
```

> **Note on bcrypt:** This version uses `bcrypt` directly rather than through `passlib`. The `passlib[bcrypt]` combination has known version incompatibilities with Python 3.12+ (`AttributeError: module 'bcrypt' has no attribute '__about__'`). Direct `bcrypt` usage resolves this.

---

## Authentication

All endpoints except `/` require a valid JWT Bearer token.

**Step 1 — Login:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Step 2 — Use the token:**
```bash
curl http://localhost:8000/records/ \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**In Swagger UI:** Click **Authorize** (🔒 top right) → paste token → click Authorize. All subsequent requests in the session will include the token automatically.

---

## Seeded Accounts

| Username | Password | Role |
|----------|----------|------|
| `admin` | `admin123` | Full access |
| `analyst` | `analyst123` | Read + insights |
| `viewer` | `viewer123` | Records and dashboard |

> Change these immediately in any non-local environment.

---

## API Reference

### Authentication

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/auth/login` | Login with username and password, receive JWT token |

### Users

| Method | Path | Role | Description |
|--------|------|------|-------------|
| `POST` | `/users/` | Admin | Create a new user |
| `GET` | `/users/` | Admin | List all users |
| `GET` | `/users/me` | All | Get your own profile |
| `GET` | `/users/{id}` | Admin | Get a user by ID |
| `PATCH` | `/users/{id}` | Admin | Update a user |
| `DELETE` | `/users/{id}` | Admin | Delete a user |

### Financial Records

| Method | Path | Role | Description |
|--------|------|------|-------------|
| `POST` | `/records/` | Admin | Create a financial record |
| `GET` | `/records/` | All | List records with optional filters |
| `GET` | `/records/{id}` | All | Get a record by ID |
| `PATCH` | `/records/{id}` | Admin | Update a record |
| `DELETE` | `/records/{id}` | Admin | Soft-delete a record |

**Query parameters for `GET /records/`:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `record_type` | `income` \| `expense` | Filter by type |
| `category` | `string` | Partial match on category name |
| `start_date` | `YYYY-MM-DD` | Filter from this date |
| `end_date` | `YYYY-MM-DD` | Filter up to this date |
| `skip` | `integer` (default: 0) | Pagination offset |
| `limit` | `integer` (default: 20, max: 100) | Page size |

### Dashboard

| Method | Path | Role | Description |
|--------|------|------|-------------|
| `GET` | `/dashboard/summary` | All | Totals, category breakdown, recent records, monthly trends |
| `GET` | `/dashboard/insights` | Analyst, Admin | Category split by type with optional date range |
| `GET` | `/dashboard/trends/weekly` | Analyst, Admin | Weekly income vs expense for last 8 weeks |

---

## Permission Matrix

| Endpoint | Viewer | Analyst | Admin |
|----------|:------:|:-------:|:-----:|
| `GET /records/` | ✅ | ✅ | ✅ |
| `POST /records/` | ❌ | ❌ | ✅ |
| `PATCH /records/{id}` | ❌ | ❌ | ✅ |
| `DELETE /records/{id}` | ❌ | ❌ | ✅ |
| `GET /dashboard/summary` | ✅ | ✅ | ✅ |
| `GET /dashboard/insights` | ❌ | ✅ | ✅ |
| `GET /dashboard/trends/weekly` | ❌ | ✅ | ✅ |
| `GET /users/me` | ✅ | ✅ | ✅ |
| `GET /users/` | ❌ | ❌ | ✅ |
| `POST /users/` | ❌ | ❌ | ✅ |
| `PATCH /users/{id}` | ❌ | ❌ | ✅ |
| `DELETE /users/{id}` | ❌ | ❌ | ✅ |

---

## Project Structure

```
codebase_2/
├── main.py                     # App entry point, lifespan, router registration, CORS
├── database.py                 # SQLAlchemy engine, session factory, DeclarativeBase
├── models.py                   # ORM models using SQLAlchemy 2.0 Mapped[] syntax
├── schemas.py                  # Pydantic v2 request/response schemas
├── security.py                 # bcrypt hashing, JWT create/decode
├── dependencies.py             # FastAPI deps: get_current_user, require_roles factory
├── routers/
│   ├── __init__.py             # Explicit imports — required for FastAPI router resolution
│   ├── auth.py                 # POST /auth/login
│   ├── users.py                # User CRUD endpoints
│   ├── records.py              # Financial record CRUD + filtering + pagination
│   └── dashboard.py            # Summary, insights, weekly trends
└── requirements.txt
```

---

## Configuration

Key settings in `main.py` and `security.py`:

| Setting | Default | How to Change |
|---------|---------|---------------|
| `SECRET_KEY` | Hardcoded string | Move to environment variable before deploying |
| `DATABASE_URL` | `sqlite:///./finance.db` | Change string in `database.py` for PostgreSQL |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `480` (8 hours) | Change in `security.py` |
| `CORS allow_origins` | `["*"]` | Restrict to your frontend domain in `main.py` |

**Switching to PostgreSQL:**
```python
# database.py — change this one line
DATABASE_URL = "postgresql://user:password@localhost:5432/finance_db"
```

Remove `connect_args={"check_same_thread": False}` — that setting is SQLite-only.

---

## Data Models

### User

```
id               INTEGER   Primary key
username         STRING    Unique, indexed
email            STRING    Unique
hashed_password  STRING    bcrypt hash
role             ENUM      viewer | analyst | admin
is_active        BOOLEAN   Default true
created_at       DATETIME  UTC timestamp
```

### FinancialRecord

```
id             INTEGER   Primary key
amount         FLOAT     Must be > 0
record_type    ENUM      income | expense
category       STRING    Max 100 characters
record_date    DATE      YYYY-MM-DD
notes          TEXT      Optional
is_deleted     BOOLEAN   Soft delete flag — default false
created_at     DATETIME  UTC timestamp
updated_at     DATETIME  Auto-updates on change
created_by_id  INTEGER   Foreign key to users
```

---

## SQLAlchemy 2.0 Style

This version uses the current SQLAlchemy 2.0 `Mapped[]` annotation style throughout. This is the recommended approach for all new SQLAlchemy projects.

```python
# Old style (legacy — still works but not recommended)
class User(Base):
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True)

# New style (SQLAlchemy 2.0 — used in this version)
class User(Base):
    id:       Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
```

Benefits: full type safety, IDE autocomplete on model attributes, compatible with mypy and pyright, no runtime type surprises.

---

## Soft Delete

Records are never physically deleted. The `DELETE` endpoint sets `is_deleted = True`. All queries filter for `is_deleted == False`.

```python
# What DELETE /records/{id} actually does:
record.is_deleted = True
db.commit()
# The record still exists in the database for audit purposes.
# It simply does not appear in any query.
```

---

## What to Change Before Production

| Item | Current State | Required Change |
|------|--------------|-----------------|
| `SECRET_KEY` | Hardcoded in `security.py` | Load from environment variable |
| CORS origins | `allow_origins=["*"]` | Restrict to actual frontend domain |
| Database | SQLite | PostgreSQL for production load |
| Token refresh | Not implemented | Add `POST /auth/refresh` endpoint |
| Tests | Not included | Write using FastAPI `TestClient` |

---

## License

MIT — see `LICENSE` for details.
