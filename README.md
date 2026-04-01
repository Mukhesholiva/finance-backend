# Finance Data Processing and Access Control Backend

A RESTful API backend for a finance dashboard system with role-based access control, built with FastAPI and SQLite.

## Features

- **User Authentication**: JWT-based authentication system
- **Role-Based Access Control**: Three user roles with different permissions
  - **Viewer**: Can view dashboard data and records
  - **Analyst**: Can view records and access detailed analytics
  - **Admin**: Full access to manage records and users
- **Financial Records Management**: Complete CRUD operations with filtering
- **Dashboard Analytics**: Summary data, category breakdowns, and trends
- **Soft Delete**: Records can be soft-deleted for data recovery
- **Input Validation**: Comprehensive request validation using Pydantic
- **Auto-generated API Docs**: Swagger UI and ReDoc

## Tech Stack

- **Framework**: FastAPI (Python 3.8+)
- **Database**: SQLite (easily switchable to PostgreSQL)
- **ORM**: SQLAlchemy
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt (passlib)
- **Validation**: Pydantic

## Project Structure

```
finance-backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database connection setup
│   ├── dependencies.py      # Auth dependencies and role checkers
│   ├── models/              # SQLAlchemy models
│   │   ├── user.py
│   │   └── financial_record.py
│   ├── schemas/             # Pydantic schemas
│   │   ├── user.py
│   │   ├── financial_record.py
│   │   └── dashboard.py
│   ├── services/            # Business logic layer
│   │   ├── user_service.py
│   │   ├── auth_service.py
│   │   ├── financial_record_service.py
│   │   └── dashboard_service.py
│   ├── routers/             # API route handlers
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── financial_records.py
│   │   └── dashboard.py
│   └── utils/
│       └── security.py      # Password hashing and JWT utilities
├── requirements.txt
├── .env.example
└── README.md
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd finance-backend
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your settings (optional for local development)
```

### 5. Run the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Login and get JWT token |

### Users (Admin only for most operations)

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/users/me` | Get current user profile | All |
| PUT | `/api/users/me` | Update current user profile | All |
| GET | `/api/users/` | List all users | Admin |
| GET | `/api/users/{id}` | Get user by ID | Admin |
| PUT | `/api/users/{id}` | Update user | Admin |
| PATCH | `/api/users/{id}/role` | Change user role | Admin |
| PATCH | `/api/users/{id}/status` | Activate/deactivate user | Admin |
| DELETE | `/api/users/{id}` | Delete user | Admin |

### Financial Records

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/records/` | List records with filters | All |
| GET | `/api/records/{id}` | Get specific record | All |
| POST | `/api/records/` | Create new record | Admin |
| PUT | `/api/records/{id}` | Update record | Admin |
| DELETE | `/api/records/{id}` | Delete record | Admin |
| GET | `/api/records/user/my-records` | Get current user's records | All |

### Dashboard

| Method | Endpoint | Description | Access |
|--------|----------|-------------|--------|
| GET | `/api/dashboard/summary` | Complete dashboard summary | All |
| GET | `/api/dashboard/totals/income` | Total income | All |
| GET | `/api/dashboard/totals/expenses` | Total expenses | All |
| GET | `/api/dashboard/totals/balance` | Net balance | All |
| GET | `/api/dashboard/categories` | Category breakdown | Analyst, Admin |
| GET | `/api/dashboard/trends` | Monthly trends | Analyst, Admin |
| GET | `/api/dashboard/recent` | Recent activity | All |

## Usage Examples

### 1. Register a User

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "username": "admin",
    "password": "admin123",
    "full_name": "Admin User",
    "role": "admin"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Create a Financial Record

```bash
curl -X POST http://localhost:8000/api/records/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your-token>" \
  -d '{
    "amount": 5000.00,
    "record_type": "income",
    "category": "Salary",
    "description": "Monthly salary",
    "date": "2024-01-15T00:00:00"
  }'
```

### 4. Get Dashboard Summary

```bash
curl http://localhost:8000/api/dashboard/summary \
  -H "Authorization: Bearer <your-token>"
```

### 5. Filter Records

```bash
# Get all expenses in January 2024
curl "http://localhost:8000/api/records/?record_type=expense&start_date=2024-01-01T00:00:00&end_date=2024-01-31T23:59:59" \
  -H "Authorization: Bearer <your-token>"
```

## Role-Based Access Control

| Feature | Viewer | Analyst | Admin |
|---------|--------|---------|-------|
| View dashboard totals | ✅ | ✅ | ✅ |
| View records | ✅ | ✅ | ✅ |
| View recent activity | ✅ | ✅ | ✅ |
| Category breakdown | ❌ | ✅ | ✅ |
| Monthly trends | ❌ | ✅ | ✅ |
| Create records | ❌ | ❌ | ✅ |
| Update records | ❌ | ❌ | ✅ |
| Delete records | ❌ | ❌ | ✅ |
| Manage users | ❌ | ❌ | ✅ |

## Data Models

### User
- `id`: Primary key
- `email`: Unique email address
- `username`: Unique username
- `hashed_password`: Bcrypt hashed password
- `full_name`: Optional full name
- `role`: viewer | analyst | admin
- `is_active`: Account status
- `created_at`: Timestamp
- `updated_at`: Timestamp

### Financial Record
- `id`: Primary key
- `amount`: Positive float value
- `record_type`: income | expense
- `category`: Category name
- `description`: Optional description
- `date`: Transaction date
- `created_by`: User ID (foreign key)
- `is_deleted`: Soft delete flag
- `created_at`: Timestamp
- `updated_at`: Timestamp

## Assumptions & Design Decisions

1. **Authentication**: JWT tokens are used for stateless authentication. Tokens expire after 30 minutes (configurable).

2. **Role Hierarchy**: Roles are distinct (not hierarchical). Each role has specific permissions.

3. **Soft Delete**: Financial records support soft delete by default. Use `permanent=true` query param for hard delete.

4. **Database**: SQLite is used for simplicity. The codebase is designed to easily switch to PostgreSQL.

5. **CORS**: Currently allows all origins for development. Should be restricted in production.

6. **Validation**: All inputs are validated using Pydantic schemas with appropriate constraints.

## Error Handling

The API returns consistent error responses:

```json
{
  "detail": "Error message here"
}
```

HTTP Status Codes:
- `200`: Success
- `201`: Created
- `204`: No Content (successful delete)
- `400`: Bad Request (validation errors)
- `401`: Unauthorized (missing/invalid token)
- `403`: Forbidden (insufficient permissions)
- `404`: Not Found
- `500`: Internal Server Error

## Future Enhancements

- [ ] Refresh tokens
- [ ] Rate limiting
- [ ] Audit logging
- [ ] Export functionality (CSV/PDF)
- [ ] Bulk operations
- [ ] Advanced search with full-text
- [ ] Caching layer
- [ ] Unit and integration tests

## License

This project is created for assessment purposes.

---

**Author**: Mukhesh Kalvapudi
**Email**: kalvapudimukesh@gmail.com
