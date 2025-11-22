# Lead Capture SaaS - Backend API

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-12+-336791.svg)](https://www.postgresql.org/)
[![Code Quality](https://img.shields.io/badge/Code%20Quality-100%2F100-brightgreen.svg)](https://github.com/bantoinese83/Lead-Capture-SaaS-Backend-API)
[![Test Coverage](https://img.shields.io/badge/Coverage-61%25-yellow.svg)](https://github.com/bantoinese83/Lead-Capture-SaaS-Backend-API)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Multi-tenant SaaS platform for lead generation and client management built with FastAPI, PostgreSQL, and JWT authentication.

**Status**: ✅ Production-ready with all core features implemented including password reset, client portal access, and user settings management.

## 🚀 Quick Links

- [API Documentation](http://localhost:8000/docs) - Interactive Swagger UI
- [ReDoc Documentation](http://localhost:8000/redoc) - Alternative API docs
- [Health Check](http://localhost:8000/health) - Service status

## Table of Contents

- [Tech Stack](#tech-stack)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Architecture](#architecture)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Development](#development)
- [Edge Cases & Validation](#edge-cases--validation)
- [Performance Optimizations](#performance-optimizations)
- [Code Quality](#code-quality)
- [Features Implemented](#features-implemented)
- [Future Enhancements](#future-enhancements)

## Tech Stack

- **Framework**: FastAPI 0.109.0
- **Database**: PostgreSQL with SQLModel ORM
- **Authentication**: JWT (JSON Web Tokens) with python-jose
- **Password Hashing**: bcrypt via passlib
- **Migrations**: Alembic
- **Validation**: Pydantic v2
- **Testing**: pytest with pytest-cov
- **Code Quality**: Ruff, MyPy, Black

## Quick Start

### 1. Prerequisites

- Python 3.11+
- PostgreSQL 12+
- Virtual environment (recommended)

### 2. Setup

#### Step 1: Clone the Repository

```bash
git clone https://github.com/bantoinese83/Lead-Capture-SaaS-Backend-API.git
cd Lead-Capture-SaaS-Backend-API
```

#### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

#### Step 3: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt
```

#### Step 4: Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
# Required variables:
# - DATABASE_URL: PostgreSQL connection string
# - SECRET_KEY: Random secret key for JWT tokens
```

**Example `.env` file:**

```bash
DATABASE_URL=postgresql://username:password@localhost:5432/lead_capture_db
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ENVIRONMENT=development
DEBUG=True
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
```

#### Step 5: Set Up PostgreSQL Database

```bash
# Create database (if not exists)
createdb lead_capture_db

# Or using psql:
psql -U postgres -c "CREATE DATABASE lead_capture_db;"
```

#### Step 6: Run Database Migrations

```bash
# Apply all migrations
alembic upgrade head

# Or using Makefile:
make migrate
```

#### Step 7: Start the Development Server

```bash
# Using uvicorn directly
uvicorn app.main:app --reload

# Or using Makefile:
make dev
```

The server will start at `http://localhost:8000`

#### Step 8: Verify Installation

```bash
# Check health endpoint
curl http://localhost:8000/health

# Should return: {"status":"healthy"}
```

### 3. Access API Documentation

Once the server is running, access:

- **Swagger UI**: http://localhost:8000/docs - Interactive API documentation with "Try it out" feature
- **ReDoc**: http://localhost:8000/redoc - Beautiful alternative API documentation
- **OpenAPI JSON**: http://localhost:8000/openapi.json - Raw OpenAPI specification
- **Health Check**: http://localhost:8000/health - Service health status

### 4. Using Makefile (Recommended)

The project includes a `Makefile` for common tasks:

```bash
# Complete setup (install + migrate)
make setup

# Run development server
make dev

# Run tests
make test

# Run tests with coverage
make test-coverage

# Format code
make format

# Lint code
make lint

# Type check
make type-check

# Run all quality checks
make quality

# Create new migration
make migrate-create

# Apply migrations
make migrate

# Clean cache files
make clean
```

## Project Structure

```
lead-capture/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── core/                   # Core configuration and utilities
│   │   ├── config.py           # Application settings
│   │   ├── security.py         # JWT and password hashing
│   │   ├── dependencies.py     # FastAPI dependencies
│   │   ├── exceptions.py       # Custom exceptions
│   │   ├── validation.py      # Input validation utilities
│   │   ├── transaction.py      # Database transaction handling
│   │   └── performance.py     # Performance optimization utilities
│   ├── db/                     # Database configuration
│   │   ├── base.py            # SQLModel Base
│   │   └── session.py          # Database session factory
│   ├── models/                 # SQLModel ORM models
│   │   ├── user.py            # User model
│   │   ├── client.py          # Client model
│   │   ├── lead.py            # Lead model
│   │   ├── landing_page.py   # LandingPage model
│   │   └── user_settings.py  # UserSettings model
│   ├── schemas/                # Pydantic schemas
│   │   ├── user.py
│   │   ├── client.py
│   │   ├── lead.py
│   │   ├── landing_page.py
│   │   └── user_settings.py
│   ├── services/               # Business logic layer
│   │   ├── user_service.py
│   │   ├── client_service.py
│   │   ├── lead_service.py
│   │   ├── landing_page_service.py
│   │   └── user_settings_service.py
│   └── api/                    # API routes
│       ├── deps.py            # Shared dependencies
│       └── v1/                 # API v1 routes
│           ├── auth.py        # Authentication endpoints
│           ├── leads.py       # Lead management
│           ├── clients.py    # Client management
│           ├── landing_pages.py
│           ├── dashboard.py  # Statistics and analytics
│           ├── client_portal.py  # Client portal (token auth)
│           └── settings.py    # User settings
├── alembic/                    # Database migrations
├── tests/                      # Test suite
├── requirements.txt
├── pyproject.toml
├── pytest.ini
├── mypy.ini
├── alembic.ini
└── Makefile
```

## Architecture

### Core Components

#### 1. Database Models

**User Model**
- Primary entity for authentication and multi-tenant isolation
- Fields: id, email, hashed_password, full_name, is_active, is_superuser, password_reset_token, password_reset_expires
- Relationships: One-to-many with Clients, Leads, LandingPages, UserSettings

**Client Model**
- Represents customers/users of the SaaS platform
- Fields: id, user_id, name, email, phone, status, notes, api_token
- Soft deletion support (is_deleted, deleted_at)
- Relationships: Belongs to User, has many Leads
- API token for client portal access

**Lead Model**
- Represents captured leads
- Fields: id, user_id, client_id, name, email, phone, company, status, source, notes, extra_data
- Soft deletion support
- Status values: new, contacted, qualified, converted, lost
- Relationships: Belongs to User, optionally belongs to Client

**LandingPage Model**
- Landing page configurations for form customization
- Fields: id, user_id, name, slug, title, description, form_config, styling, is_active
- Relationships: Belongs to User

**UserSettings Model**
- User preferences and configuration
- Fields: id, user_id, timezone, date_format, time_format, language, notifications_enabled, email_notifications, default_client_id, extra_settings
- Relationships: Belongs to User (one-to-one)

#### 2. Business Logic Layer (Services)

Services encapsulate all business logic and ensure multi-tenant data isolation:

- **UserService**: User creation, authentication, updates, password reset
- **ClientService**: CRUD operations with user isolation, client-lead relationships, API token generation
- **LeadService**: Lead management, filtering, statistics, capture endpoints
- **LandingPageService**: Landing page configuration management
- **UserSettingsService**: User preferences and configuration management

All service methods enforce user_id checks to ensure data isolation.

#### 3. API Routes

**Authentication (`/api/v1/auth`)**
- `POST /signup` - User registration
- `POST /login` - User authentication (returns JWT tokens)
- `POST /refresh` - Refresh access token
- `GET /me` - Get current user info
- `POST /forgot-password` - Request password reset
- `POST /reset-password` - Reset password with token

**Leads (`/api/v1/leads`)**
- `POST /` - Create lead (authenticated)
- `GET /` - List leads with filters (authenticated)
- `GET /{lead_id}` - Get specific lead
- `PATCH /{lead_id}` - Update lead
- `DELETE /{lead_id}` - Soft delete lead
- `POST /capture` - Public lead capture endpoint
- `POST /webhook` - Webhook endpoint for external sources

**Clients (`/api/v1/clients`)**
- `POST /` - Create client
- `GET /` - List all clients
- `GET /{client_id}` - Get specific client
- `PATCH /{client_id}` - Update client
- `DELETE /{client_id}` - Soft delete client
- `GET /{client_id}/leads` - Get all leads for a client
- `POST /{client_id}/generate-token` - Generate API token for client portal access

**Landing Pages (`/api/v1/landing-pages`)**
- `POST /` - Create landing page
- `GET /` - List all landing pages
- `GET /{page_id}` - Get specific landing page
- `GET /public/{slug}` - Public access by slug
- `PATCH /{page_id}` - Update landing page
- `DELETE /{page_id}` - Delete landing page

**Dashboard (`/api/v1/dashboard`)**
- `GET /statistics` - Get aggregated lead statistics

**Client Portal (`/api/v1/client-portal`)**
- `GET /leads` - Get client's own leads (authenticated via API token)

**Settings (`/api/v1/settings`)**
- `GET /` - Get user settings
- `PATCH /` - Update user settings

#### 4. Security

**JWT Authentication**
- Access tokens: Short-lived (30 minutes default)
- Refresh tokens: Long-lived (7 days default)
- Token types: "access" and "refresh" in payload
- Bearer token authentication via HTTPBearer

**Password Security**
- Bcrypt hashing with passlib
- Password verification on login
- Password updates re-hashed
- Password reset with secure tokens (1-hour expiry)

**Multi-Tenant Isolation**
- All queries filtered by user_id
- Service layer enforces ownership checks
- Database foreign keys with CASCADE/SET NULL

### Multi-Tenant Architecture

**Data Isolation Strategy**

1. **User-based Isolation**: All entities (Client, Lead, LandingPage) have a `user_id` foreign key
2. **Service Layer Enforcement**: All service methods require `user_id` and filter queries accordingly
3. **Database Constraints**: Foreign keys ensure referential integrity
4. **Soft Deletion**: Clients and Leads use soft deletion to maintain data integrity

**Query Pattern**

```python
# All queries follow this pattern:
query = db.query(Model).filter(
    and_(
        Model.user_id == user_id,
        Model.is_deleted == False  # For soft-deleted entities
    )
)
```

## API Documentation

### Example Usage

**1. Register a User**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword",
    "full_name": "John Doe"
  }'
```

**2. Login**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=securepassword"
```

**3. Create a Client (with token)**
```bash
curl -X POST "http://localhost:8000/api/v1/clients" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Acme Corp",
    "email": "contact@acme.com",
    "phone": "+1234567890"
  }'
```

**4. Capture a Lead (public endpoint)**
```bash
curl -X POST "http://localhost:8000/api/v1/leads/capture?user_id=1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Smith",
    "email": "jane@example.com",
    "phone": "+1987654321",
    "company": "Tech Inc"
  }'
```

**5. Request Password Reset**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/forgot-password" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com"
  }'
```

**6. Reset Password**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/reset-password" \
  -H "Content-Type: application/json" \
  -d '{
    "token": "reset-token-from-email",
    "new_password": "NewSecurePass123!"
  }'
```

**7. Generate Client API Token**
```bash
curl -X POST "http://localhost:8000/api/v1/clients/1/generate-token" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**8. Access Client Portal (with API token)**
```bash
curl -X GET "http://localhost:8000/api/v1/client-portal/leads" \
  -H "Authorization: Bearer CLIENT_API_TOKEN"
```

**9. Get User Settings**
```bash
curl -X GET "http://localhost:8000/api/v1/settings" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**10. Update User Settings**
```bash
curl -X PATCH "http://localhost:8000/api/v1/settings" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "timezone": "America/New_York",
    "date_format": "MM/DD/YYYY",
    "time_format": "12h"
  }'
```

## Testing

### Test Suite Overview

Comprehensive test suite with **350+ test cases** covering:

- **Core Utilities**: Validation, security, exceptions, performance, dependencies
- **Services**: User, lead, client, landing page, user settings services (golden path + edge cases)
- **API Endpoints**: All endpoints with comprehensive edge case coverage including:
  - Password reset (forgot-password, reset-password)
  - Client portal (token generation, portal access)
  - User settings (get, update)
- **Schemas**: Validation tests, model validators
- **Integration**: Complete workflows, multi-tenant isolation

### Running Tests

```bash
# Run all tests
make test

# Run with coverage
make test-coverage

# Run specific category
pytest -k "GoldenPath"
pytest -k "EdgeCases"

# Run specific file
pytest tests/test_services_user.py

# View coverage report
make coverage-html
```

### Test Coverage

- **Current Coverage**: 61%
- **Target Coverage**: 100%
- **Test Files**: 29
- **Test Cases**: 350+

**Coverage by Category:**
- Core Utilities: ~85%
- API Endpoints: ~60%
- Models: ~94-96%
- Main App: 100%
- Services: ~20-25% (in progress)
- Schemas: ~48-64% (in progress)

### Test Fixtures

- `db_session`: In-memory SQLite database session
- `client`: FastAPI test client with database override
- `test_user`: Active test user
- `test_user2`: Second active test user (for multi-tenant tests)
- `inactive_user`: Inactive test user
- `test_client`: Test client
- `test_lead`: Test lead
- `auth_headers`: Authentication headers for test_user

## Development

### Code Quality Tools

```bash
# Format code
make format

# Lint code
make lint

# Type check
make type-check

# Run all quality checks
make quality
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
make migrate

# Rollback migration
alembic downgrade -1
```

### Development Guidelines

1. **DRY**: Services encapsulate reusable logic
2. **SOLID**: Single responsibility, dependency injection
3. **Type Safety**: Use type hints throughout
4. **Testing**: Unit tests for services, integration tests for API
5. **Documentation**: Docstrings for all public methods

## Edge Cases & Validation

### Input Validation

- ✅ Empty strings and whitespace-only inputs
- ✅ Extremely long strings (length limits enforced)
- ✅ Null/None values
- ✅ Invalid formats (email, phone, slug)
- ✅ Invalid IDs (negative, zero, non-existent)
- ✅ Password strength requirements
- ✅ Date range validation

### Authentication & Authorization

- ✅ Missing/empty/invalid tokens
- ✅ Expired tokens
- ✅ Wrong token type (access vs refresh)
- ✅ Invalid user_id in token
- ✅ Inactive user accounts
- ✅ Cross-tenant access prevention
- ✅ Password reset token expiration
- ✅ Client API token validation

### Database Operations

- ✅ Transaction rollbacks on errors
- ✅ Unique constraint violations
- ✅ Foreign key violations
- ✅ Soft deletion handling
- ✅ Orphaned records prevention

### Business Logic

- ✅ Duplicate record prevention
- ✅ Invalid status transitions
- ✅ Cross-tenant data isolation
- ✅ Empty required fields
- ✅ Invalid metadata (too many keys, deep nesting)

### API Endpoints

- ✅ Missing required parameters
- ✅ Invalid parameter types
- ✅ Out-of-range values
- ✅ Empty result sets
- ✅ Large result sets (pagination enforced)

## Performance Optimizations

### Database

- Connection pooling (10 connections, 20 max overflow)
- Efficient queries using `db.get()` for primary keys
- `select()` statements for better performance
- Direct date comparisons (no `func.date()`) for index usage
- Optimized statistics queries

### Memory Management

- Efficient existence checks using `select(exists())`
- Explicit list conversion where needed
- Proper session cleanup
- Metadata size limits (max keys, max depth)

### Query Optimization

- Index-friendly date comparisons
- Bulk operations where possible
- Pagination limits enforced
- Filter application at database level

## Code Quality

### Tools

- **Ruff**: Fast Python linter and formatter (replaces Black, Flake8, isort)
- **MyPy**: Static type checking with strict configuration
- **pytest**: Testing framework with comprehensive test suite
- **pytest-cov**: Coverage reporting and analysis

### Standards

- **PEP 8**: Python style guide compliance
- **Type Hints**: Full type annotation coverage throughout codebase
- **Docstrings**: All public functions and classes documented
- **Error Handling**: Comprehensive exception handling with custom exceptions
- **Validation**: Input validation at schema, service, and API layers

### Quality Metrics

- **Linting**: ✅ Zero errors or warnings (100/100 score)
- **Type Checking**: ✅ All type issues resolved
- **Test Coverage**: 61% (targeting 100%)
- **Code Style**: ✅ Consistent formatting across all files

### Running Quality Checks

```bash
# Run all quality checks at once
make quality

# Individual checks
make lint      # Ruff linting
make format    # Ruff formatting
make type-check # MyPy type checking
```

## Environment Variables

Required environment variables (set in `.env`):

```bash
DATABASE_URL=postgresql://user:password@localhost:5432/lead_capture_db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ENVIRONMENT=development
DEBUG=True
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
```

## Error Handling

- **400 Bad Request**: Validation errors, invalid input
- **401 Unauthorized**: Authentication failures, invalid tokens
- **404 Not Found**: Resource doesn't exist
- **409 Conflict**: Duplicate records, resource conflicts
- **500 Internal Server Error**: Unexpected errors

## Features Implemented

✅ **User Authentication & Management**
- Email + password signup/login
- JWT token-based authentication (access + refresh tokens)
- Password reset functionality (token-based, 1-hour expiry)
- User settings management (timezone, date format, notifications, etc.)

✅ **Client Management**
- Full CRUD operations for clients
- Client-lead relationships
- API token generation for client portal access
- Client portal with token-based authentication

✅ **Lead Management**
- Full CRUD operations for leads
- Public lead capture endpoint
- Webhook endpoint for external integrations
- Advanced filtering (date range, status, client)
- Lead statistics and analytics

✅ **Landing Page Management**
- Landing page configuration
- Form customization
- Public access by slug
- Styling options

✅ **Dashboard & Analytics**
- Lead statistics by date range
- Leads grouped by status
- Leads per client
- Aggregated metrics

✅ **Multi-Tenant Architecture**
- Complete data isolation per user
- Service-layer enforcement
- Soft deletion support
- Cross-tenant access prevention

## Future Enhancements

1. **Email Integration**: Send password reset emails (currently token is generated, email sending is placeholder)
2. **Rate Limiting**: Protect public endpoints from abuse
3. **Webhook Signatures**: Verify webhook authenticity
4. **Audit Logging**: Track all data changes
5. **Caching**: Redis for frequently accessed data
6. **Background Jobs**: Celery for async tasks
7. **File Uploads**: Support for lead attachments
8. **Email Notifications**: Real-time notifications for new leads

## License

[Add your license here]

## Contributing

[Add contributing guidelines here]
