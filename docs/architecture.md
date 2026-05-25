# System Architecture

## Overview

```mermaid
graph TB
    Browser[Browser]
    Nginx[Nginx :80]
    Frontend[Frontend SPA<br/>Vue 3 + Element Plus]
    Backend[Backend API<br/>Django + DRF]
    Postgres[(PostgreSQL 14)]
    Redis[(Redis 6.2)]
    Prometheus[Prometheus]
    Grafana[Grafana]

    Browser --> Nginx
    Nginx -->|/API/*| Backend
    Nginx -->|/*| Frontend
    Backend --> Postgres
    Backend --> Redis
    Backend --> Prometheus
    Prometheus --> Grafana
```

## Module Architecture

```mermaid
graph LR
    DS[DataSource] --> Sync[Sync Task]
    Sync --> Exec[Execution Monitor]
    ETL[ETL Flow] --> Runtime[ETL Runtime]
    Dashboard[Dashboard] --> Chart[Chart Widget]
    WS[Workspace] --> Member[Members]
    WS --> Ann[Announcements]
    WS --> Task[Tasks]
    Audit[Audit Log] --> Backend
    Auth[Auth JWT] --> Backend
```

## Request Lifecycle

```mermaid
sequenceDiagram
    Client->>Nginx: HTTP Request
    Nginx->>Backend: Proxy /api/*
    Backend->>Middleware: ExceptionHandler
    Middleware->>Auth: JWT Authentication
    Auth->>Permission: RBAC Check
    Permission->>View: Process Request
    View->>Service: Business Logic
    Service->>DB: Query
    DB-->>Service: Result
    Service-->>View: Response
    View-->>Client: JSON Response
    Backend->>Audit: Log Request
    Backend->>Metrics: Record Metrics
```

## ETL Runtime Execution

```mermaid
sequenceDiagram
    Client->>API: POST /run/
    API->>Dispatcher: dispatch(run_id)
    Dispatcher->>Executor: execute_run(run_id)
    Executor->>TopoSort: topological_sort(nodes, edges)
    loop Each Node
        Executor->>NodeRun: run node
        NodeRun-->>Executor: success/failed/skipped
    end
    Executor->>Audit: log execution
    Executor->>Metrics: etl_run_total++
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Vue 3, Element Plus, Vue Flow, ECharts, Pinia |
| Backend | Django 5.x, DRF, SimpleJWT, drf-spectacular |
| Database | PostgreSQL 14, Redis 6.2 |
| Testing | pytest, pytest-django |
| CI/CD | GitHub Actions |
| Monitoring | Prometheus, Grafana, django-prometheus |
| Container | Docker, Docker Compose, Nginx |
