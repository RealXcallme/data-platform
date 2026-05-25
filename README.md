# Big Data Collaborative Management System V1.0

Production-grade ETL & Analytics Platform with visual pipeline designer, RBAC, and full audit trail.

## CI Status

[![CI](https://github.com/your-org/data-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/data-platform/actions/workflows/ci.yml)

## Architecture

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│  Nginx   │───→│ Frontend │    │ Backend  │───→│PostgreSQL│    │  Redis   │
│   :80    │    │   Vue 3  │    │  Django  │    │   14     │    │   6.2    │
└──────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘
                                      │
                           ┌──────────┴──────────┐
                           │  Prometheus :9090    │
                           │  Grafana    :3000    │
                           └─────────────────────┘
```

## Quick Start

```bash
# Development
cd backend && python manage.py runserver
cd frontend && npm run dev

# Production
docker compose -f docker-compose.production.yml up --build -d
curl http://localhost/health/

# Tests
cd backend && python -m pytest -q          # 29 tests
cd frontend && npm run build                # 0 errors

# Monitoring
docker compose -f docker-compose.monitoring.yml up -d
# Grafana: http://localhost:3000 (admin/admin)
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Vue 3, Element Plus, Vue Flow, ECharts, Pinia |
| Backend | Django 5.x, DRF, SimpleJWT, drf-spectacular |
| Database | PostgreSQL 14, Redis 6.2 |
| Testing | pytest (29 tests) |
| CI/CD | GitHub Actions |
| Monitoring | Prometheus, Grafana, django-prometheus |
| Docs | Swagger, ReDoc, Mermaid diagrams |

## Modules

| Module | Description | Status |
|--------|-------------|--------|
| DataSource | Multi-source connection management | ✅ |
| Sync Task | Data sync configuration & execution | ✅ |
| ETL Flow | Visual pipeline designer (vue-flow) | ✅ |
| Runtime | Flow execution engine + polling | ✅ |
| Analytics | Dashboard builder with ECharts | ✅ |
| RBAC | JWT auth + role-based permissions | ✅ |
| Workspace | Team collaboration (members/announcements/tasks) | ✅ |
| Audit | Full audit logging with trace_id | ✅ |
| Monitoring | Prometheus metrics + Grafana dashboards | ✅ |

## API Docs

- Swagger UI: `http://localhost:8000/api/docs/swagger/`
- ReDoc: `http://localhost:8000/api/docs/redoc/`
- Schema: `http://localhost:8000/api/schema/`

## Documentation

| Doc | Content |
|-----|---------|
| [Architecture](docs/architecture.md) | System design, modules, request flow |
| [Backend](docs/backend.md) | API modules, directory structure |
| [Frontend](docs/frontend.md) | Components, patterns, mock system |
| [Auth](docs/auth.md) | JWT lifecycle, RBAC, auto-refresh |
| [Runtime](docs/runtime.md) | Execution flow, dispatcher/executor split |
| [Monitoring](docs/monitoring.md) | Metrics, Prometheus, Grafana, trace_id |
| [Deployment](docs/deployment.md) | Docker, env vars, CI pipeline |
| [Deployment](docs/cloud-deployment.md) | Ubuntu server deployment guide |
| [API](docs/api.md) | Full API reference |

## Screenshots

> Screenshot placeholders — replace with actual images.

| Page | Preview |
|------|---------|
| Dashboard | `![Dashboard](./screenshots/dashboard.png)` |
| ETL Designer | `![ETL Designer](./screenshots/etl-designer.png)` |
| Runtime | `![Runtime](./screenshots/runtime.png)` |
| Analytics | `![Analytics](./screenshots/analytics.png)` |
| Workspace | `![Workspace](./screenshots/workspace.png)` |
| Audit Log | `![Audit](./screenshots/audit.png)` |

## Runtime Demo

```
Flow: Source → Mapping → Filter → Sink
Run:  POST /etl-flows/{id}/run/
Poll: GET  /etl-runs/{id}/ every 2s
View: Node borders colored by run_status
      success=green, failed=red, skipped=yellow
```

## Monitoring

```bash
docker compose -f docker-compose.monitoring.yml up -d
```

- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000` (admin/admin)
- Metrics: `http://localhost:8000/metrics`

## Swagger API

```bash
python manage.py runserver
# → http://localhost:8000/api/docs/swagger/
```

## License

MIT
