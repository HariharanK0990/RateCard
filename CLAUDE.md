# Rate Card Management System

## Overview
CRM system for managing price catalogs (Rate Cards) with Per Asset and Per Seat pricing models. Includes approval workflows, version control, and audit trails.

## Tech Stack
- **Backend**: FastAPI + AWS Lambda (Mangum) + Python 3.11
- **Database**: AWS RDS (PostgreSQL) + SQLAlchemy 2.0 ORM + Alembic
- **Frontend**: React + TypeScript

## Project Structure
```
backend/
  app/
    main.py          # FastAPI entry point
    database.py      # SQLAlchemy setup
    models/          # ORM models
    schemas/         # Pydantic schemas
    routers/         # API endpoints
    services/        # Business logic
  lambda_handler.py  # Mangum wrapper
  alembic/           # Migrations

frontend/
  src/
    components/      # React components
    pages/           # Route pages
    services/        # API client
```

## Commands
```bash
# Backend
cd backend && uvicorn app.main:app --reload

# Migrations
alembic upgrade head
alembic revision --autogenerate -m "message"

# Frontend
cd frontend && npm run dev
```

## Key Business Rules
- **Pricing Models**: Per Asset (flat/tiered + surge) or Per Seat (role-based)
- **Statuses**: Draft → Pending Approval → Approved/Rejected
- **Versioning**: Editing approved cards creates new version, old becomes inactive
- **RBAC**: CRM edits, CCO/Sales Lead approves, BU Head/Finance view-only, PM/TL no access
- **Validation**: Unique catalog names, mandatory fields (Name, Currency, HSN Code)

## Environment Variables
```
DATABASE_URL=postgresql://user:pass@host.neon.tech/db?sslmode=require
CORS_ORIGINS=http://localhost:3000
```
