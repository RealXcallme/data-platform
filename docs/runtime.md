# ETL Runtime Architecture

## Execution Flow

```mermaid
sequenceDiagram
    Client->>API: POST /etl-flows/{id}/run/
    API->>DB: Create ETLFlowRun(status=pending, snapshot)
    API->>Dispatcher: dispatch(run_id)
    Dispatcher->>Executor: execute_run(run_id) [sync]
    Executor->>TopoSort: topological_sort(nodes, edges)
    TopoSort-->>Executor: ordered nodes
    loop Each Node
        Executor->>Node: Check predecessor status
        Node-->>Executor: failed/skipped? → skip
        Executor->>Node: Check force_fail?
        Node-->>Executor: true → status=failed
        Executor->>Node: Simulate success
        Node-->>Executor: output_rows, duration
        Executor->>DB: Create ETLNodeRun
    end
    Executor->>DB: Update ETLFlowRun(status, counts)
    API-->>Client: { run_id, status }
```

## Status Machine

```
ETLFlowRun:  pending → running → success/failed
ETLNodeRun:  pending → running → success/failed/skipped
```

## Frontend Polling

```mermaid
flowchart TD
    Mount[onMounted] --> Load[GET /etl-runs/:id]
    Load --> Check{status?}
    Check -->|pending/running| Poll[Poll every 2s]
    Check -->|success/failed| Done[Stop polling]
    Poll --> Load
```

## Dispatcher / Executor Split

```
runtime_dispatcher.dispatch(run_id)
  └── runtime_executor.execute_run(run_id)
        ├── topological_sort()
        ├── execute_node() × N
        └── aggregate_stats()

Future: dispatcher → Celery.send_task('execute_run', [run_id])
```

## Force Fail Mechanism

```
node.data.force_fail = true
  → runtime_executor detects flag
  → node marked "failed"
  → downstream nodes marked "skipped"
  → flow status = "failed"
```

## Snapshot Immutability

```
POST /run/:
  snapshot_json = deepcopy(flow.canvas_json)
  → stored in ETLFlowRun
  → future flow edits don't affect this run
  → run always reflects the state at execution time
```
