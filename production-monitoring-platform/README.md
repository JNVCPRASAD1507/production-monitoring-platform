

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


## Day 2 -Service Management Module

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

## Day 3 – Monitoring and Metrics Collection

### Features Implemented

- Heartbeat collection for registered services.
- Service status tracking (`healthy`, `degraded`, `down`, `unknown`).
- Heartbeat history API.
- Service heartbeat success ratio.
- CPU and memory metric ingestion.
- Metric history and filtering.
- Prometheus request counter.
- Prometheus HTTP response-time histogram.
- `/metrics` endpoint for Prometheus scraping.

### Monitoring APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/services/{service_id}/heartbeat` | Record heartbeat |
| POST | `/api/v1/services/{service_id}/metrics` | Record metric |
| GET | `/api/v1/services/{service_id}/metrics` | Retrieve metrics |
| GET | `/api/v1/services/{service_id}/heartbeats` | Retrieve heartbeat history |
| GET | `/api/v1/services/{service_id}/uptime` | Retrieve heartbeat success summary |
| GET | `/metrics` | Prometheus metrics |

### Database Changes

New tables:
- `heartbeat_events`
- `metric_records`

Updated `services` table:
- `status`
- `last_heartbeat_at`

### Testing

Run monitoring tests:

```powershell
python -m pytest tests/test_monitoring.py -v
```

Run all tests:

```powershell
python -m pytest -v
```

### Prometheus Metrics

The `/metrics` endpoint exposes:
- `http_requests_total`
- `http_request_duration_seconds`

### Important Note

The current uptime summary represents the percentage of successful heartbeat records, not actual wall-clock service uptime.

Authentication, background health checks, alerting, metric retention, and Grafana dashboards are planned for future development.