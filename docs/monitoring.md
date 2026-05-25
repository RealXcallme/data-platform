# Monitoring & Observability

## Metrics

| Metric | Type | Description |
|--------|------|-------------|
| `django_http_requests_total_by_method` | Counter | Request count by method |
| `django_http_requests_latency_seconds` | Histogram | Request duration |
| `django_http_responses_total_by_status` | Counter | Response count by status code |
| `django_model_inserts_total` | Counter | DB insert count by model |
| `etl_run_total` | Counter | ETL executions (status, trigger_mode) |
| `etl_run_duration_seconds` | Summary | ETL execution duration |

## Prometheus

```yaml
# prometheus.yml
scrape_configs:
  - job_name: 'django-backend'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/metrics'
```

Access: `http://localhost:9090`

## Grafana

```bash
docker compose -f docker-compose.monitoring.yml up -d
```

Access: `http://localhost:3000`
- Default: admin / admin
- Add Data Source: Prometheus → `http://prometheus:9090`
- Import Dashboard: ID `11017` (Django Prometheus)

## Trace ID Flow

```mermaid
flowchart LR
    Request --> MW[ExceptionHandlerMiddleware]
    MW -->|trace_id = uuid4| Headers[X-Trace-Id header]
    MW --> Log[logger.info trace_id]
    Response -->|X-Trace-Id header| Client
    Error -->|trace_id in response body| Client
```

Trace ID appears in:
- Response body: `{"trace_id": "a1b2c3d4e5f6a7b8"}`
- Response header: `X-Trace-Id: a1b2c3d4e5f6a7b8`
- Log files: `grep a1b2c3d4 logs/app.log`

## Logging Levels

| Level | Trigger |
|-------|---------|
| INFO | Normal request (200) |
| WARNING | Client error (4xx), Slow (>500ms) |
| ERROR | Server error (5xx), Very slow (>2s) |

## Health Check

```
GET /health/
→ {"status":"ok","version":"1.0.0","services":{"db":"ok","redis":"ok"}}
```

## Docker Monitoring Stack

```
docker-compose.monitoring.yml:
  prometheus → port 9090
  grafana     → port 3000
```
