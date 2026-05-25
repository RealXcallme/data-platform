# Frontend Architecture

## Directory Structure

```
frontend/src/
├── components/
│   ├── common/          # ErrorCard, AppPagination, AppPageHeader, etc.
│   ├── datasource/      # DataSourceList, Detail, FormDialog, StatusTag
│   ├── sync/            # SyncTaskList, Detail, StatusTag
│   ├── etl/             # FlowCanvas, NodeLibrary, Nodes (4 types)
│   ├── analytics/       # ChartWidget
│   ├── collaboration/   # Member/Announcement/Comment/Task/Resource panels
│   └── audit/           # AuditDetailDrawer
├── composables/
│   ├── useFlowDesigner.js   # ETL editor state center
│   ├── useAutoSave.js       # Debounced auto-save
│   ├── useDirtyGuard.js     # beforeunload + route leave
│   ├── useLocalBackup.js    # localStorage draft recovery
│   └── useListPage.js       # List page state abstraction
├── constants/
│   ├── datasource.js / sync.js / etl.js / analytics.js / collaboration.js / audit.js / permissions.js
├── layouts/            # MainLayout (sidebar + header)
├── mock/               # Mock data + handlers (auth/datasource/sync/etl/analytics/workspace/audit/runtime/execution)
├── router/             # Vue Router with route guards + RBAC
├── services/           # Domain service files (auth/datasource/sync/etl/analytics/workspace/audit/runtime)
├── stores/             # Pinia auth store
├── styles/             # tokens.scss, common.scss, theme.scss
├── utils/              # request.js, notify.js, error.js, format.js
└── views/              # Page components (list/detail/runtime/designer)
```

## Key Patterns

### List Page Pattern (useListPage)
All 6 list pages use `useListPage` composable:
- DataSourceList, SyncTaskList, ETLFlowList, DashboardList, WorkspaceList, AuditLogList

### ETL Editor Architecture
```
FlowDesigner (wiring)
  ├── useFlowDesigner (state center)
  ├── useAutoSave (debounce 1000ms)
  ├── useDirtyGuard (leave protection)
  └── FlowCanvas (render-only)
        ├── NodeLibrary (drag source)
        ├── VueFlow (canvas)
        └── NodeConfigPanel (schema-driven)
```

### Mock System
Mock handlers use mutable in-memory arrays for full CRUD simulation:
- `mock/data.js` → seed data
- `mock/store.js` → shared mutable state
- `mock/handlers/*.js` → domain handlers
- `mock/index.js` → route dispatcher

### Tech Stack
| Category | Library |
|----------|---------|
| Framework | Vue 3 (Composition API) |
| UI | Element Plus |
| State | Pinia |
| HTTP | Axios |
| Charts | ECharts + vue-echarts |
| Flow Editor | @vue-flow/core |
| Routing | Vue Router 4 |
