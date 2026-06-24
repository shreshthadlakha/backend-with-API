# Finance Data Processing & Access Control Backend

A clean, production-ready REST API for a finance dashboard. Built with **FastAPI + SQLite + SQLAlchemy**.

---

## Tech Stack

| Component     | Choice            | Why                                          |
|---------------|-------------------|----------------------------------------------|
| Framework     | FastAPI           | Fast, modern, auto-generates Swagger docs     |
| Database      | SQLite            | Zero setup — single file, great for demos    |
| ORM           | SQLAlchemy 2.0    | Clean, Pythonic, supports SQLite natively     |
| Validation    | Pydantic v2       | Built into FastAPI, strict type checking      |
| Auth          | JWT (python-jose) | Stateless tokens, industry standard           |
| Passwords     | bcrypt (passlib)  | Secure one-way hashing                       |

---

## Project Structure

```
finance_backend/
├── main.py            # App entry point, startup seed, router registration
├── database.py        # SQLite engine and session factory
├── models.py          # SQLAlchemy ORM models (User, FinancialRecord)
├── schemas.py         # Pydantic request/response schemas
├── security.py        # JWT creation/verification, password hashing
├── dependencies.py    # FastAPI dependencies: auth guard, role enforcement
├── routers/
│   ├── auth.py        # POST /auth/login
│   ├── users.py       # CRUD for users
│   ├── records.py     # CRUD for financial records with filtering
│   └── dashboard.py   # Summary, insights, weekly trends
├── requirements.txt
└── README.md
```

---

## Setup & Run

```bash
# 1. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
uvicorn main:app --reload

# API is now live at:  http://localhost:8000
# Swagger UI at:       http://localhost:8000/docs
# ReDoc at:            http://localhost:8000/redoc
```

The database file `finance.db` is created automatically on first run, and seed data is inserted.

---

## Default Seeded Accounts

| Username | Password    | Role    |
|----------|-------------|---------|
| admin    | admin123    | admin   |
| analyst  | analyst123  | analyst |
| viewer   | viewer123   | viewer  |

---

## Authentication

All endpoints (except `/` and `/auth/login`) require a JWT Bearer token.

**Step 1 — Login:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -d "username=admin&password=admin123" \
  -H "Content-Type: application/x-www-form-urlencoded"
```

**Step 2 — Use the token:**
```bash
curl http://localhost:8000/records/ \
  -H "Authorization: Bearer <your_token>"
```

---

## Role Permissions

| Endpoint                        | Viewer | Analyst | Admin |
|---------------------------------|--------|---------|-------|
| GET  /records/                  | ✅     | ✅      | ✅    |
| GET  /records/{id}              | ✅     | ✅      | ✅    |
| POST /records/                  | ❌     | ❌      | ✅    |
| PATCH /records/{id}             | ❌     | ❌      | ✅    |
| DELETE /records/{id}            | ❌     | ❌      | ✅    |
| GET  /dashboard/summary         | ✅     | ✅      | ✅    |
| GET  /dashboard/insights        | ❌     | ✅      | ✅    |
| GET  /dashboard/trends/weekly   | ❌     | ✅      | ✅    |
| GET  /users/me                  | ✅     | ✅      | ✅    |
| GET  /users/                    | ❌     | ❌      | ✅    |
| POST /users/                    | ❌     | ❌      | ✅    |
| PATCH /users/{id}               | ❌     | ❌      | ✅    |
| DELETE /users/{id}              | ❌     | ❌      | ✅    |

---

## API Endpoints

### Auth
| Method | Path          | Description                     |
|--------|---------------|---------------------------------|
| POST   | /auth/login   | Login and receive a JWT token   |

### Users
| Method | Path             | Description                     |
|--------|------------------|---------------------------------|
| POST   | /users/          | Create a user (Admin)           |
| GET    | /users/          | List all users (Admin)          |
| GET    | /users/me        | Get your own profile (All)      |
| GET    | /users/{id}      | Get user by ID (Admin)          |
| PATCH  | /users/{id}      | Update user (Admin)             |
| DELETE | /users/{id}      | Delete user (Admin)             |

### Financial Records
| Method | Path                | Description                             |
|--------|---------------------|-----------------------------------------|
| POST   | /records/           | Create a record (Admin)                 |
| GET    | /records/           | List records with filters (All)         |
| GET    | /records/{id}       | Get a record by ID (All)                |
| PATCH  | /records/{id}       | Update a record (Admin)                 |
| DELETE | /records/{id}       | Soft-delete a record (Admin)            |

**Record Filters (query params):** `record_type`, `category`, `start_date`, `end_date`, `skip`, `limit`

### Dashboard
| Method | Path                        | Description                              |
|--------|-----------------------------|------------------------------------------|
| GET    | /dashboard/summary          | Full summary: totals, trends (All)       |
| GET    | /dashboard/insights         | Category breakdown by type (Analyst+)   |
| GET    | /dashboard/trends/weekly    | Weekly income vs expense (Analyst+)     |

---

## Data Model

### User
```
id, username, email, hashed_password, role (viewer|analyst|admin), is_active, created_at
```

### FinancialRecord
```
id, amount, record_type (income|expense), category, record_date, notes,
is_deleted (soft delete), created_at, updated_at, created_by_id
```

---

## Design Decisions & Assumptions

1. **SQLite chosen for simplicity.** Swap to PostgreSQL by changing `DATABASE_URL` in `database.py` — everything else stays the same.
2. **Soft delete** — records are marked `is_deleted=True` instead of being physically removed, preserving audit history.
3. **Analyst role** can read all records and access aggregated insights but cannot write or modify data.
4. **Passwords are bcrypt-hashed** — never stored in plain text.
5. **JWT tokens expire in 8 hours** — configurable in `security.py`.
6. **No refresh token** — for simplicity. In production, add a refresh token flow.
7. **Pagination** is supported on `GET /records/` via `skip` and `limit` query params.
8. **CORS is open (`*`)** for local development. Restrict `allow_origins` in production.
9. **Category filtering** uses `ILIKE` (case-insensitive partial match).
10. **Amount must be positive** — the `record_type` field (income/expense) carries the sign meaning.

---

## Example: Create a Record

```bash
curl -X POST http://localhost:8000/records/ \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 5000,
    "record_type": "income",
    "category": "Consulting",
    "record_date": "2024-04-01",
    "notes": "Q1 project delivery"
  }'
```

## Example: Get Dashboard Summary

```bash
curl http://localhost:8000/dashboard/summary \
  -H "Authorization: Bearer <any_token>"
```
