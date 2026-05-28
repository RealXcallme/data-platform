# Backend Architecture

## Directory Structure

```
backend/
├── config/
│   ├── settings/           # base / development / production / test
│   ├── urls.py
│   └── middleware.py
├── auth_api/               # JWT login/refresh/me/logout
├── data/                   # DataSource CRUD
├── sync/                   # SyncTask + Runtime engine
├── etl/                    # ETL Flow + Runtime
│   ├── models.py           # ETLFlow, ETLFlowRun, ETLNodeRun
│   ├── runtime_engine.py   # topological_sort
│   ├── runtime_dispatcher.py  # dispatch → executor
│   ├── runtime_executor.py    # execute_run (simulation)
│   └── run_views.py        # Run API
├── analytics/              # Dashboard + ChartWidget + Data API
├── collaboration/          # Workspace + Member + Announcement + Task + Resource + Comment
├── audit/                  # AuditLog + middleware + service
├── permissions/            # RBAC constants + decorator
├── common/                 # response.py + exceptions.py + middleware.py
└── tests/                  # pytest test suite
```

## API Modules

| Prefix | Module | Endpoints |
|--------|--------|-----------|
| `/api/v1/auth/` | JWT Auth | login, refresh, me, logout |
| `/api/v1/datasources/` | DataSource | CRUD, test, health |
| `/api/v1/sync-tasks/` | SyncTask | CRUD, enable, disable, execute, history |
| `/api/v1/etl-flows/` | ETL Flow | CRUD, validate, run |
| `/api/v1/etl-runs/` | ETL Runtime | detail, graph |
| `/api/v1/workspaces/` | Workspace | CRUD, member, announcement, comment, task, resource |
| `/api/v1/dashboards/` | Analytics | CRUD |
| `/api/v1/widgets/` | Chart | CRUD, data |
| `/api/v1/executions/` | Monitor | list, stats, trends |
| `/api/v1/audit-logs/` | Audit | list, filter |

## Response Format

```json
{
  "code": 200,
  "message": "Success",
  "data": {...},
  "trace_id": "a1b2c3d4e5f6a7b8",
  "timestamp": "2026-05-25T22:00:00Z"
}
```

## Settings Environment

| Env | DJANGO_SETTINGS_MODULE | DEBUG | DB |
|-----|----------------------|-------|-----|
| Dev | config.settings.development | True | SQLite |
| Test | config.settings.test | False | SQLite :memory: |
| Prod | config.settings.production | False | PostgreSQL |
