# API Reference

## Base URL

```
http://localhost/api/v1/
```

## Swagger UI

```
http://localhost:8000/api/docs/swagger/
http://localhost:8000/api/docs/redoc/
http://localhost:8000/api/schema/      (OpenAPI 3.0.3 YAML)
```

## Auth

```
POST   /auth/login/       { username, password }  → { access_token, refresh_token, user }
POST   /auth/refresh/     { refresh }             → { access_token, refresh_token }
POST   /auth/logout/      { refresh }             → { message }
GET    /auth/me/           Authorization: Bearer   → { user, permissions, role }
```

## DataSource

```
GET    /datasources/         ?page=&page_size=&search=&type=&status=
POST   /datasources/         { name, type, host, port, database, username, password }
GET    /datasources/{id}/
PUT    /datasources/{id}/
DELETE /datasources/{id}/
POST   /datasources/{id}/test/
GET    /datasources/health/
```

## SyncTask

```
GET    /sync-tasks/          ?page=&page_size=&search=&mode=&status=
POST   /sync-tasks/          { name, datasource_id, mode, target_table, frequency, cron_expression }
GET    /sync-tasks/{id}/
PUT    /sync-tasks/{id}/
DELETE /sync-tasks/{id}/
POST   /sync-tasks/{id}/enable/
POST   /sync-tasks/{id}/disable/
POST   /sync-tasks/{id}/execute/
GET    /sync-tasks/{id}/history/
```

## ETL Flow

```
GET    /etl-flows/           ?page=&page_size=&search=&status=
POST   /etl-flows/           { name, canvas_json }
GET    /etl-flows/{id}/       → includes canvas_json
PUT    /etl-flows/{id}/
DELETE /etl-flows/{id}/
POST   /etl-flows/{id}/validate/
POST   /etl-flows/{id}/run/   → { run_id, status }
```

## ETL Runtime

```
GET    /etl-flows/{id}/runs/        → paginated history
GET    /etl-runs/{id}/              → run detail + node_runs
GET    /etl-runs/{id}/graph/        → canvas with run_status
```

## Workspace

```
GET    /workspaces/          ?page=&page_size=&search=
POST   /workspaces/          { name, description }
GET    /workspaces/{id}/
PUT    /workspaces/{id}/
DELETE /workspaces/{id}/     → CASCADE

GET    /workspaces/{id}/members/
POST   /workspaces/{id}/members/       { username, role }
DELETE /workspaces/{id}/members/{mid}/

GET    /workspaces/{id}/announcements/
POST   /workspaces/{id}/announcements/  { title, content, pinned }
PUT    /workspaces/{id}/announcements/{aid}/
DELETE /workspaces/{id}/announcements/{aid}/

GET    /workspaces/{id}/comments/
POST   /workspaces/{id}/comments/       { content, resource_type, resource_id }

GET    /workspaces/{id}/tasks/         ?status=&assignee=
POST   /workspaces/{id}/tasks/          { title, assignee, status, priority, due_date }
PUT    /workspaces/{id}/tasks/{tid}/
DELETE /workspaces/{id}/tasks/{tid}/

GET    /workspaces/{id}/resources/
POST   /workspaces/{id}/resources/      { resource_type, resource_id, resource_name }
DELETE /workspaces/{id}/resources/{rid}/
```

## Analytics

```
GET    /dashboards/          ?page=&page_size=&search=
POST   /dashboards/          { name, description }
GET    /dashboards/{id}/     → includes widgets
PUT    /dashboards/{id}/
DELETE /dashboards/{id}/

GET    /dashboards/{id}/widgets/
POST   /dashboards/{id}/widgets/  { title, chart_type }
PUT    /widgets/{id}/
DELETE /widgets/{id}/
POST   /widgets/{id}/data/        → ECharts-ready data
```

## Execution Monitor

```
GET    /executions/          ?page=&page_size=&search=&status=&task_id=&start_date=&end_date=
GET    /executions/stats/    → today stats + recent runs
GET    /executions/trends/   ?days=7 → 7-day trend data
```

## Audit

```
GET    /audit-logs/          ?page=&page_size=&module=&action=&operator=&status=&method=&start_date=&end_date=
```

## Common Query Parameters

| Param | Type | Description |
|-------|------|-------------|
| page | int | Page number (default 1) |
| page_size | int | Items per page (default 20) |
| search | string | Search keyword |
