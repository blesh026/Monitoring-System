# PulseWatch

PulseWatch is a production-inspired API Monitoring Platform built using FastAPI, PostgreSQL, SQLAlchemy, Docker, and Grafana. It continuously monitors APIs, collects health metrics, evaluates alert rules, and provides real-time observability through dashboards. The architecture is designed to support future AI-powered incident analysis and intelligent alert explanations.

---

# Table of Contents

- Overview
- Motivation
- Features
- Technology Stack
- Architecture
- Workflow
- Project Structure
- Database
- API Endpoints
- Installation
- Docker
- Grafana
- Future AI Integration
- Future Improvements
- Documentation

---

# Overview

Modern applications rely on numerous APIs communicating with each other. When one API becomes slow or unavailable, the overall system can be affected.

PulseWatch continuously monitors registered APIs and automatically records:

- Health status
- Response time
- Uptime
- Failure rate
- Alert history

The collected information is visualized through Grafana dashboards, making it easier to understand the health of monitored services.

Unlike a traditional CRUD project, PulseWatch focuses on backend system design, monitoring architecture, scheduling, metrics computation, and alert generation.

---

# Motivation

The purpose of this project is to understand how monitoring platforms such as Datadog, Better Stack, New Relic, and UptimeRobot work internally.

Rather than consuming existing monitoring services, this project recreates many of the backend concepts involved in building one.

The project emphasizes:

- Backend architecture
- Scheduler design
- Metrics engineering
- Alert systems
- REST API design
- Authentication
- Database design
- Production-oriented development

---

# Features

## Authentication

- User Registration
- User Login
- JWT Authentication
- Password Hashing
- Protected Endpoints

## Service Management

Users can:

- Register services
- Update services
- Delete services
- View monitored services

Each service belongs to exactly one authenticated user.

## Health Monitoring

Background schedulers continuously monitor every registered service.

Each health check stores:

- HTTP Status
- Response Time
- Timestamp
- Success or Failure

## Metrics Engine

Automatically computes:

- Average Response Time
- Failure Rate
- Uptime Percentage
- Total Health Checks

## Alert Engine

Supports configurable alert rules for every monitored service.

Current alert types:

- High Latency
- Service Down
- High Failure Rate

Triggered alerts are stored inside the database for future analysis.

## Dashboard

Grafana visualizes:

- Total Services
- Healthy Services
- Down Services
- Uptime
- Response Time
- Failure Rate
- Alert History

---

# Technology Stack

| Category | Technologies |
|----------|--------------|
| Backend | FastAPI, SQLAlchemy |
| Database | PostgreSQL |
| Authentication | JWT, OAuth2, Passlib |
| Monitoring | APScheduler, HTTPX |
| Visualization | Grafana |
| Containerization | Docker, Docker Compose |
| Future AI | Google Gemini API |

---

# High-Level Architecture

```text
                         User
                           │
                           ▼
                   FastAPI REST API
                           │
      ┌──────────────┬───────────────┬──────────────┐
      │              │               │              │
      ▼              ▼               ▼              ▼
 Authentication   Services      Monitoring      Metrics
      │              │               │              │
      └──────────────┴───────────────┴──────────────┘
                           │
                    PostgreSQL Database
                           │
            ┌──────────────┴──────────────┐
            │                             │
            ▼                             ▼
      Grafana Dashboard           Future AI Layer
```

---

# Workflow

```
User Registration

↓

Service Registration

↓

Health Scheduler Starts

↓

Health Checks Performed

↓

Results Stored

↓

Metrics Computed

↓

Alert Rules Evaluated

↓

Alerts Generated

↓

Grafana Dashboard Updated

↓

Future AI Analysis

↓

Professional Email Notification
```

---

# Project Structure

```text
PulseWatch/

├── app/
│   ├── routers/
│   ├── services/
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── oauth.py
│   ├── config.py
│   └── utils.py
│
├── alembic/
│
├── docs/
│   ├── README.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── API_REFERENCE.md
│   ├── SETUP.md
│   ├── DEPLOYMENT.md
│   ├── GRAFANA.md
│   ├── AI_ROADMAP.md
│   └── DOCKER.md
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── main.py
```

---

# Database

The project currently uses the following tables:

| Table | Purpose |
|--------|---------|
| users | Stores registered users |
| services | Stores monitored services |
| health_checks | Stores monitoring history |
| alert_rules | Stores alert configurations |
| alerts | Stores triggered alerts |

Detailed database documentation is available in:

```
docs/DATABASE.md
```

---

# API Endpoints

| Module | Endpoint |
|---------|----------|
| Authentication | POST /login |
| Authentication | POST /register |
| Services | POST /services |
| Services | GET /services |
| Services | PUT /services/{id} |
| Services | DELETE /services/{id} |
| Metrics | GET /metrics/{service_id} |
| Alerts | POST /alerts/rules/{service_id} |
| Alerts | GET /alerts/history |

Complete API documentation is available in:

```
docs/API_REFERENCE.md
```

---

# Installation

Clone the repository.

```bash
git clone <repository-url>
```

Create a virtual environment.

```bash
python -m venv venv
```

Activate the virtual environment.

Windows

```bash
venv\Scripts\activate
```

Linux

```bash
source venv/bin/activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

Apply database migrations.

```bash
alembic upgrade head
```

Run the application.

```bash
uvicorn app.main:app --reload
```

Swagger Documentation

```
http://localhost:8000/docs
```

---

# Docker

The application is designed to run inside Docker containers.

Containers include:

- FastAPI
- PostgreSQL
- Grafana

To start the project:

```bash
docker compose up --build
```

More information:

```
docs/DOCKER.md
```

---

# Grafana

Grafana connects directly to PostgreSQL and visualizes:

- Uptime
- Average Response Time
- Failure Rate
- Alert History
- Healthy Services
- Down Services

Setup instructions:

```
docs/GRAFANA.md
```

---

# Future AI Integration

The planned AI module will generate intelligent incident reports after an alert is triggered.

Workflow:

```
Alert

↓

Gemini AI

↓

Incident Analysis

↓

Possible Causes

↓

Investigation Steps

↓

Professional Email

↓

User
```

The AI layer will assist engineers by converting technical alerts into understandable reports rather than replacing the alert engine itself.

---

# Future Improvements

- Email Notifications
- Slack Integration
- Telegram Notifications
- AI Incident Reports
- Root Cause Analysis
- Predictive Alerts
- Kubernetes Deployment
- Prometheus Integration
- Distributed Monitoring

---

# Documentation

Detailed documentation is available inside the `docs` directory.

| File | Description |
|------|-------------|
| ARCHITECTURE.md | Backend Architecture |
| DATABASE.md | Database Design |
| API_REFERENCE.md | API Documentation |
| SETUP.md | Local Development Setup |
| DOCKER.md | Docker Guide |
| GRAFANA.md | Grafana Setup |
| AI_ROADMAP.md | Planned AI Features |
| DEPLOYMENT.md | Production Deployment |

---

# License

This project is intended for educational purposes and backend engineering practice.

---

# Author

Govind Singh Rathore

Information Technology Student

Backend Developer specializing in FastAPI, PostgreSQL, Docker, and Observability Systems.