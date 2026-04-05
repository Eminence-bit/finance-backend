# Finance Backend Setup

## Overview

This FastAPI backend includes:
- CRUD APIs for users and financial records
- Header-based authentication with RBAC
- Dashboard analytics
- Input validation, pagination, and logging
- Seed script, health endpoint, Docker support, and environment configuration

## Setup

### 1. Create `.env`

Copy `.env.example` to `.env` and confirm values:

```bash
copy .env.example .env
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
python main.py
```

Open `http://localhost:8000` and use `/docs` for API exploration.

## Health Endpoint

- `GET /health`

Response:

```json
{
  "success": true,
  "data": {
    "status": "ok",
    "database": "connected",
    "timestamp": "2026-04-05T12:00:00Z"
  }
}
```

## Seed Data

Run the seed script to populate sample users and records:

```bash
python seed.py
```

## API Endpoints

### Users
- `POST /api/v1/users/` - Create user (ADMIN only)
- `GET /api/v1/users/{user_id}` - Get user
- `GET /api/v1/users/` - List users (ADMIN only)
- `PATCH /api/v1/users/{user_id}` - Update user (ANALYST+)
- `DELETE /api/v1/users/{user_id}` - Delete user (ADMIN only)

### Financial Records
- `POST /api/v1/records/` - Create record (ANALYST+)
- `GET /api/v1/records/{record_id}` - Get record
- `GET /api/v1/records/` - List records with pagination and filters
- `PATCH /api/v1/records/{record_id}` - Update record (ANALYST+)
- `DELETE /api/v1/records/{record_id}` - Delete record (ADMIN only)

### Dashboard
- `GET /api/v1/records/dashboard/summary` - User dashboard summary
- `GET /api/v1/records/anomalies` - Detect high-value transactions

## RBAC Roles

- **viewer**: read-only access
- **analyst**: create/update records, view analytics
- **admin**: full access, manage users

## Example Requests

### Create a user

```bash
curl -X POST "http://localhost:8000/api/v1/users/" \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 1" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepass123",
    "role": "analyst"
  }'
```

### List records with pagination

```bash
curl "http://localhost:8000/api/v1/records/?limit=20&offset=0&category=salary"
```

### Create a financial record

```bash
curl -X POST "http://localhost:8000/api/v1/records/" \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 1" \
  -d '{
    "amount": 1500.00,
    "category": "Salary",
    "description": "Monthly pay",
    "transaction_type": "income",
    "transaction_date": "2026-04-05T09:00:00"
  }'
```

## Docker Support

Build and run with Docker:

```bash
docker compose up --build
```

## Testing

Run the test suite:

```bash
pytest
```

## Environment Configuration

The application loads settings from `.env` via `app/core/config.py`. Key values:

- `DATABASE_URL`
- `DEBUG`
- `APP_NAME`
- `API_VERSION`

## Notes

- Pagination limits are enforced to prevent large query abuse.
- All responses follow a consistent `{ success, data }` structure.
- The seed script is available for quick local setup.
