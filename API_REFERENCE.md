# API Quick Reference

## Server Status

**Base URL**: `http://localhost:8000`
**API Docs**: `http://localhost:8000/docs` (Swagger UI)
**ReDoc**: `http://localhost:8000/redoc`

## Health & Root Endpoints

### Health Check
```bash
GET /health
```
Response:
```json
{
  "status": "ok",
  "app": "Finance Data Processing System"
}
```

### Root Info
```bash
GET /
```
Response:
```json
{
  "message": "Welcome to Finance Data Processing System",
  "version": "v1",
  "docs": "/docs"
}
```

---

## User Management API

### Create User
```bash
POST /api/v1/users/
Content-Type: application/json

{
  "username": "john_analyst",
  "email": "john@company.com",
  "password": "SecurePass123!",
  "role": "analyst"
}
```

**Available Roles**: `viewer`, `analyst`, `admin`

**Response** (201 Created):
```json
{
  "id": 1,
  "username": "john_analyst",
  "email": "john@company.com",
  "role": "analyst",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00"
}
```

### Get User by ID
```bash
GET /api/v1/users/1
```

### List All Users
```bash
GET /api/v1/users/
GET /api/v1/users/?skip=0&limit=10
```

### Update User
```bash
PATCH /api/v1/users/1
Content-Type: application/json

{
  "role": "admin",
  "is_active": true
}
```

### Delete User
```bash
DELETE /api/v1/users/1
```
Response: 204 No Content

---

## Financial Records API

### Create Financial Record
```bash
POST /api/v1/records/
Content-Type: application/json

{
  "user_id": 1,
  "amount": 2500.00,
  "category": "Salary",
  "description": "Monthly salary",
  "transaction_type": "income",
  "transaction_date": "2024-01-15T10:00:00"
}
```

**Transaction Types**: `income`, `expense`

**Response** (201 Created):
```json
{
  "id": 1,
  "user_id": 1,
  "amount": 2500.00,
  "category": "Salary",
  "description": "Monthly salary",
  "transaction_type": "income",
  "transaction_date": "2024-01-15T10:00:00",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Get Record by ID
```bash
GET /api/v1/records/1?user_id=1
```

### List Records with Filtering
```bash
GET /api/v1/records/?user_id=1
GET /api/v1/records/?user_id=1&category=Salary
GET /api/v1/records/?user_id=1&transaction_type=income
GET /api/v1/records/?user_id=1&start_date=2024-01-01T00:00:00&end_date=2024-01-31T23:59:59
```

**Query Parameters**:
- `user_id`: (required) User ID
- `category`: Filter by category
- `transaction_type`: Filter by income/expense
- `start_date`: Filter from date (ISO 8601)
- `end_date`: Filter to date (ISO 8601)
- `skip`: Pagination offset (default: 0)
- `limit`: Pagination limit (default: 100)

### Update Record
```bash
PATCH /api/v1/records/1?user_id=1
Content-Type: application/json

{
  "amount": 2600.00,
  "category": "Salary",
  "description": "Monthly salary - revised"
}
```

### Delete Record
```bash
DELETE /api/v1/records/1?user_id=1
```
Response: 204 No Content

---

## Dashboard Analytics API

### Get Complete Dashboard
```bash
GET /api/v1/records/{user_id}/dashboard
```

**Response**:
```json
{
  "summary": {
    "total_income": 5000.00,
    "total_expense": 1200.50,
    "net_balance": 3799.50,
    "transaction_count": 15
  },
  "category_breakdown": [
    {
      "category": "Salary",
      "total_income": 5000.00,
      "total_expense": 0.00,
      "net": 5000.00
    },
    {
      "category": "Groceries",
      "total_income": 0.00,
      "total_expense": 400.50,
      "net": -400.50
    },
    {
      "category": "Utilities",
      "total_income": 0.00,
      "total_expense": 150.00,
      "net": -150.00
    }
  ],
  "weekly_trends": [
    {
      "week_start": "2023-12-31T00:00:00",
      "income": 2500.00,
      "expense": 150.00,
      "net": 2350.00
    },
    {
      "week_start": "2024-01-07T00:00:00",
      "income": 2500.00,
      "expense": 1050.50,
      "net": 1449.50
    }
  ]
}
```

---

## Common HTTP Status Codes

- **200 OK**: Request successful
- **201 Created**: Resource created successfully
- **204 No Content**: Request successful, no content to return (delete)
- **400 Bad Request**: Invalid input or validation error
- **404 Not Found**: Resource not found
- **422 Unprocessable Entity**: Validation error in request body
- **500 Internal Server Error**: Server error

---

## Error Response Format

```json
{
  "detail": "User with ID 999 not found"
}
```

---

## Testing with cURL Examples

### Create a user and record, then view dashboard

```bash
# 1. Create user
USER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo_user",
    "email": "demo@example.com",
    "password": "Demo123456!",
    "role": "analyst"
  }')

USER_ID=$(echo $USER_RESPONSE | grep -o '"id":[0-9]*' | head -1 | grep -o '[0-9]*')
echo "Created user with ID: $USER_ID"

# 2. Create income record
curl -s -X POST http://localhost:8000/api/v1/records/ \
  -H "Content-Type: application/json" \
  -d "{
    \"user_id\": $USER_ID,
    \"amount\": 3000.00,
    \"category\": \"Salary\",
    \"description\": \"Monthly salary\",
    \"transaction_type\": \"income\",
    \"transaction_date\": \"2024-01-15T10:00:00\"
  }"

# 3. Create expense record
curl -s -X POST http://localhost:8000/api/v1/records/ \
  -H "Content-Type: application/json" \
  -d "{
    \"user_id\": $USER_ID,
    \"amount\": 500.00,
    \"category\": \"Groceries\",
    \"description\": \"Weekly groceries\",
    \"transaction_type\": \"expense\",
    \"transaction_date\": \"2024-01-15T14:00:00\"
  }"

# 4. View dashboard
curl -s http://localhost:8000/api/v1/records/$USER_ID/dashboard | python -m json.tool
```

---

## Development Workflow

1. **Make code changes**: Edit files in `app/` directory
2. **Automatic reload**: Uvicorn watches files and reloads automatically
3. **Test changes**: Visit `http://localhost:8000/docs` and try endpoints
4. **Check logs**: Terminal shows request logs and errors
