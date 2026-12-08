

# Production Monitoring Platform

A Python-based backend platform for monitoring
application health, collecting metrics, managing
logs, and detecting production failures.

## Technology Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Uvicorn
- Pytest

## Current Features

- Application health endpoint
- Database readiness endpoint
- PostgreSQL connectivity check
- Centralized application configuration
- Basic application logging
- Automated API tests

## Local Setup

### 1. Clone the repository

git clone YOUR_REPOSITORY_URL

### 2. Create virtual environment

python -m venv venv

### 3. Activate environment

Windows PowerShell:

.\venv\Scripts\Activate.ps1

### 4. Install dependencies

python -m pip install -r requirements.txt

### 5. Configure environment

Create a .env file using .env.example.

### 6. Start application

uvicorn app.main:app --reload

## API Documentation

http://127.0.0.1:8000/docs

## Health Endpoints

GET /health

GET /ready

-------------------------------------------------------------------------------------------------------------


## Service Management Module

Implemented service registration and management
using FastAPI and PostgreSQL.

### Features

- Create monitored services
- Retrieve registered services
- Retrieve service by ID
- Update service configuration
- Delete services
- Environment-based filtering
- Active/inactive filtering
- Pagination
- Duplicate service validation
- Database migrations using Alembic

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/v1/services | Create service |
| GET | /api/v1/services | List services |
| GET | /api/v1/services/{id} | Get service |
| PATCH | /api/v1/services/{id} | Update service |
| DELETE | /api/v1/services/{id} | Delete service |

### Testing

Run automated tests:

python -m pytest -v

---------------------------------------------------------------------------------------------------------------