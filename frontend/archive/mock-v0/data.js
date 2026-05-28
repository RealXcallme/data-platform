// Mock 数据定义 —— 结构与 Django REST Framework 响应一致

export const users = {
  admin: {
    id: 1, username: 'admin', password: 'admin123', name: '系统管理员',
    email: 'admin@bigdata.com', role: 'admin', avatar: null,
    department: '技术部', phone: '13800000001', date_joined: '2024-01-01T00:00:00Z'
  },
  analyst: {
    id: 2, username: 'analyst', password: 'analyst123', name: '数据分析师',
    email: 'analyst@bigdata.com', role: 'analyst', avatar: null,
    department: '数据部', phone: '13800000002', date_joined: '2024-02-15T00:00:00Z'
  },
  developer: {
    id: 3, username: 'developer', password: 'developer', name: '开发者',
    email: 'dev@bigdata.com', role: 'developer', avatar: null,
    department: '技术部', phone: '13800000003', date_joined: '2024-03-01T00:00:00Z'
  },
  viewer: {
    id: 4, username: 'viewer', password: 'viewer', name: '只读用户',
    email: 'viewer@bigdata.com', role: 'viewer', avatar: null,
    department: '外部', phone: '13800000004', date_joined: '2024-04-01T00:00:00Z'
  }
}

export const dashboardStats = {
  total_data_sources: 24, healthy_data_sources: 21, running_tasks: 156,
  pending_alerts: 3, active_users: 128, total_etl_flows: 45,
  cpu_usage_percent: 51, memory_usage_percent: 70, storage_usage_percent: 46
}

// 数据源种子数据 —— mock CRUD 时克隆到内存数组
export const datasourceSeeds = [
  { id: 1, name: 'MySQL-主库', type: 'MySQL', host: '10.0.1.100', port: 3306, database: 'main_db', username: 'root', password: 'enc_secret_01', status: 'healthy', description: '生产环境主库', created_at: '2026-05-20T08:00:00Z', updated_at: '2026-05-25T08:00:00Z' },
  { id: 2, name: 'Oracle-数据仓库', type: 'Oracle', host: '10.0.1.101', port: 1521, database: 'dw', username: 'dw_admin', password: 'enc_secret_02', status: 'healthy', description: '数据仓库', created_at: '2026-05-18T10:00:00Z', updated_at: '2026-05-24T10:00:00Z' },
  { id: 3, name: 'PostgreSQL-报表库', type: 'PostgreSQL', host: '10.0.1.102', port: 5432, database: 'reports', username: 'reader', password: 'enc_secret_03', status: 'healthy', description: '报表只读副本', created_at: '2026-05-15T14:00:00Z', updated_at: '2026-05-23T14:00:00Z' },
  { id: 4, name: 'Kafka-日志流', type: 'Kafka', host: '10.0.2.50', port: 9092, database: '', username: '', password: '', status: 'healthy', description: '实时日志消费', created_at: '2026-05-10T09:00:00Z', updated_at: '2026-05-25T09:00:00Z' },
  { id: 5, name: 'MongoDB-用户行为', type: 'MongoDB', host: '10.0.3.20', port: 27017, database: 'user_behavior', username: 'mongo_admin', password: 'enc_secret_05', status: 'abnormal', description: '用户行为日志库 — 连接超时', created_at: '2026-05-08T11:00:00Z', updated_at: '2026-05-25T07:00:00Z' },
  { id: 6, name: 'Elasticsearch-搜索', type: 'Elasticsearch', host: '10.0.4.10', port: 9200, database: '', username: '', password: '', status: 'healthy', description: '全文搜索集群', created_at: '2026-04-20T16:00:00Z', updated_at: '2026-05-22T16:00:00Z' },
  { id: 7, name: 'Redis-缓存', type: 'Redis', host: '10.0.5.10', port: 6379, database: '0', username: '', password: 'enc_secret_07', status: 'unknown', description: '会话缓存', created_at: '2026-05-01T08:00:00Z', updated_at: '2026-05-25T08:00:00Z' },
  { id: 8, name: 'SQL Server-财务', type: 'SQL Server', host: '10.0.6.50', port: 1433, database: 'finance', username: 'sa', password: 'enc_secret_08', status: 'healthy', description: '财务系统数据库', created_at: '2026-03-15T10:00:00Z', updated_at: '2026-05-25T10:00:00Z' },
]

// 同步任务种子数据（datasource_id 对应 datasourceSeeds 中的 id）
export const syncTaskSeeds = [
  { id: 1, name: 'MySQL用户全量同步', datasource_id: 1, mode: 'full', target_table: 'ods_users', primary_key: 'id', incremental_field: '', frequency: 'daily', cron_expression: '', status: 'enabled', last_run_at: '2026-05-25T02:00:00Z', next_run_at: '2026-05-26T02:00:00Z', created_at: '2026-05-20T08:00:00Z', updated_at: '2026-05-25T08:00:00Z' },
  { id: 2, name: 'Oracle DW增量同步', datasource_id: 2, mode: 'incremental', target_table: 'dw_facts', primary_key: 'fact_id', incremental_field: 'etl_time', frequency: 'hourly', cron_expression: '', status: 'enabled', last_run_at: '2026-05-25T16:00:00Z', next_run_at: '2026-05-25T17:00:00Z', created_at: '2026-05-18T10:00:00Z', updated_at: '2026-05-25T10:00:00Z' },
  { id: 3, name: 'PG报表全量同步', datasource_id: 3, mode: 'full', target_table: 'rpt_daily', primary_key: 'id', incremental_field: '', frequency: 'manual', cron_expression: '', status: 'paused', last_run_at: null, next_run_at: null, created_at: '2026-05-15T14:00:00Z', updated_at: '2026-05-23T14:00:00Z' },
  { id: 4, name: 'Kafka事件增量同步', datasource_id: 4, mode: 'incremental', target_table: 'stream_events', primary_key: 'event_id', incremental_field: 'event_time', frequency: 'manual', cron_expression: '', status: 'failed', last_run_at: '2026-05-25T09:15:00Z', next_run_at: null, created_at: '2026-05-10T09:00:00Z', updated_at: '2026-05-25T09:30:00Z' },
  { id: 5, name: 'Mongo行为全量同步', datasource_id: 5, mode: 'full', target_table: 'ods_behaviors', primary_key: '_id', incremental_field: '', frequency: 'weekly', cron_expression: '', status: 'paused', last_run_at: null, next_run_at: null, created_at: '2026-05-08T11:00:00Z', updated_at: '2026-05-25T07:00:00Z' },
  { id: 6, name: 'ES索引增量同步', datasource_id: 6, mode: 'incremental', target_table: 'search_index', primary_key: 'doc_id', incremental_field: 'indexed_at', frequency: 'cron', cron_expression: '0 */6 * * *', status: 'enabled', last_run_at: '2026-05-25T12:00:00Z', next_run_at: '2026-05-25T18:00:00Z', created_at: '2026-04-20T16:00:00Z', updated_at: '2026-05-22T16:00:00Z' },
]

// 执行记录种子数据
export const syncRunSeeds = [
  { id: 1, task_id: 1, status: 'success', started_at: '2026-05-25T02:00:00Z', finished_at: '2026-05-25T02:02:35Z', duration_seconds: 155, rows_synced: 45600, error_message: '' },
  { id: 2, task_id: 1, status: 'success', started_at: '2026-05-24T02:00:00Z', finished_at: '2026-05-24T02:02:10Z', duration_seconds: 130, rows_synced: 45200, error_message: '' },
  { id: 3, task_id: 2, status: 'success', started_at: '2026-05-25T16:00:00Z', finished_at: '2026-05-25T16:00:45Z', duration_seconds: 45, rows_synced: 12300, error_message: '' },
  { id: 4, task_id: 4, status: 'failed',  started_at: '2026-05-25T09:15:00Z', finished_at: '2026-05-25T09:15:12Z', duration_seconds: 12, rows_synced: 0, error_message: 'Consumer group timeout' },
  { id: 5, task_id: 6, status: 'success', started_at: '2026-05-25T12:00:00Z', finished_at: '2026-05-25T12:05:20Z', duration_seconds: 320, rows_synced: 89000, error_message: '' },
]

// 分析看板种子数据
export const dashboardSeeds = [
  { id: 1, name: '运营数据看板', description: '核心运营指标一览', status: 'active', layout_json: {}, created_at: '2026-05-20T08:00:00Z', updated_at: '2026-05-25T08:00:00Z' },
  { id: 2, name: '技术监控看板', description: '系统性能监控', status: 'draft', layout_json: {}, created_at: '2026-05-18T10:00:00Z', updated_at: '2026-05-24T10:00:00Z' },
]

export const widgetSeeds = [
  { id: 1, dashboard_id: 1, title: '用户增长趋势', chart_type: 'line', data_source_type: 'mock', config_json: {}, position: 0, created_at: '2026-05-21T08:00:00Z', updated_at: '2026-05-25T08:00:00Z' },
  { id: 2, dashboard_id: 1, title: '流量来源分布', chart_type: 'pie', data_source_type: 'mock', config_json: {}, position: 1, created_at: '2026-05-22T08:00:00Z', updated_at: '2026-05-25T08:00:00Z' },
  { id: 3, dashboard_id: 1, title: '区域销售对比', chart_type: 'bar', data_source_type: 'mock', config_json: {}, position: 2, created_at: '2026-05-23T08:00:00Z', updated_at: '2026-05-25T08:00:00Z' },
]

// ETL 流程种子数据
export const etlFlowSeeds = [
  { id: 1, name: '用户数据清洗流程', description: 'MySQL → 去重 → 字段映射 → PG', status: 'draft',
    canvas_json: { nodes: [], edges: [] },
    created_at: '2026-05-20T08:00:00Z', updated_at: '2026-05-25T08:00:00Z' },
  { id: 2, name: '订单ETL管道', description: 'Oracle → 过滤 → 聚合 → ClickHouse', status: 'active',
    canvas_json: {
      nodes: [
        { id: 'n1', type: 'source', position: { x: 100, y: 200 }, data: { label: 'Oracle-订单库', datasource_id: 2 } },
        { id: 'n2', type: 'filter', position: { x: 400, y: 200 }, data: { label: '过滤', condition: "status = 'paid'" } },
        { id: 'n3', type: 'sink', position: { x: 700, y: 200 }, data: { label: 'ClickHouse', target_table: 'dim_orders' } },
      ],
      edges: [
        { id: 'e1', source: 'n1', target: 'n2' },
        { id: 'e2', source: 'n2', target: 'n3' },
      ],
    },
    created_at: '2026-05-18T10:00:00Z', updated_at: '2026-05-24T10:00:00Z' },
  { id: 3, name: '日志归档流程', description: 'Kafka → ES 索引', status: 'archived',
    canvas_json: {
      nodes: [
        { id: 'n1', type: 'source', position: { x: 100, y: 150 }, data: { label: 'Kafka-日志流', datasource_id: 4 } },
        { id: 'n2', type: 'mapping', position: { x: 400, y: 150 }, data: { label: '字段映射', mappings: [{ source: 'raw', target: 'message' }] } },
        { id: 'n3', type: 'sink', position: { x: 700, y: 150 }, data: { label: 'ES', target_table: 'logs_index' } },
      ],
      edges: [
        { id: 'e1', source: 'n1', target: 'n2' },
        { id: 'e2', source: 'n2', target: 'n3' },
      ],
    },
    created_at: '2026-05-10T09:00:00Z', updated_at: '2026-05-20T09:00:00Z' },
]

export const recentTasks = [
  { id: 1, name: 'MySQL数据同步', type: 'sync', status: 'success', start_time: '2026-05-25T09:45:00Z', duration_seconds: 155, owner: '张三' },
  { id: 2, name: 'ETL清洗任务-订单', type: 'etl', status: 'running', start_time: '2026-05-25T10:25:00Z', duration_seconds: null, owner: '李四' },
  { id: 3, name: 'Oracle数据抽取', type: 'extract', status: 'success', start_time: '2026-05-25T09:30:00Z', duration_seconds: 320, owner: '张三' },
  { id: 4, name: 'Kafka消息消费', type: 'stream', status: 'failed', start_time: '2026-05-25T09:15:00Z', duration_seconds: 190, owner: '王五', error_msg: 'Consumer group timeout' },
  { id: 5, name: '报表数据刷新', type: 'report', status: 'success', start_time: '2026-05-25T09:00:00Z', duration_seconds: 105, owner: '赵六' },
]

// 工作空间种子数据
export const workspaceSeeds = [
  { id: 1, name: '数据团队协作空间', description: '数据工程组日常工作空间', status: 'active', created_by: 'admin', created_at: '2026-05-15T08:00:00Z', updated_at: '2026-05-25T08:00:00Z' },
  { id: 2, name: '产品分析空间', description: '产品数据分析与报表', status: 'active', created_by: 'developer', created_at: '2026-05-18T10:00:00Z', updated_at: '2026-05-24T10:00:00Z' },
]

export const workspaceMemberSeeds = [
  { id: 1, workspace_id: 1, username: 'admin', role: 'owner', joined_at: '2026-05-15T08:00:00Z' },
  { id: 2, workspace_id: 1, username: 'zhangsan', role: 'member', joined_at: '2026-05-16T08:00:00Z' },
  { id: 3, workspace_id: 1, username: 'lisi', role: 'viewer', joined_at: '2026-05-17T08:00:00Z' },
  { id: 4, workspace_id: 2, username: 'developer', role: 'owner', joined_at: '2026-05-18T10:00:00Z' },
  { id: 5, workspace_id: 2, username: 'wangwu', role: 'member', joined_at: '2026-05-19T10:00:00Z' },
]

export const workspaceAnnouncementSeeds = [
  { id: 1, workspace_id: 1, title: '系统升级通知', content: '本周五22:00系统升级维护', author: 'admin', pinned: true, created_at: '2026-05-20T08:00:00Z', updated_at: '2026-05-20T08:00:00Z' },
  { id: 2, workspace_id: 1, title: '日报模板更新', content: '请使用新版日报模板', author: 'zhangsan', pinned: false, created_at: '2026-05-22T08:00:00Z', updated_at: '2026-05-22T08:00:00Z' },
  { id: 3, workspace_id: 2, title: 'Q2分析报告发布', content: 'Q2产品数据分析已完成', author: 'developer', pinned: true, created_at: '2026-05-23T10:00:00Z', updated_at: '2026-05-23T10:00:00Z' },
]

export const workspaceCommentSeeds = [
  { id: 1, workspace_id: 1, resource_type: 'task', resource_id: 1, content: '需要优先处理', author: 'zhangsan', parent_id: null, created_at: '2026-05-21T08:00:00Z' },
]

export const workspaceTaskSeeds = [
  { id: 1, workspace_id: 1, title: '数据源健康检查报告', description: '', assignee: 'zhangsan', status: 'todo', priority: 'high', due_date: '2026-06-01', created_by: 'admin', created_at: '2026-05-20T08:00:00Z', updated_at: '2026-05-20T08:00:00Z' },
  { id: 2, workspace_id: 1, title: 'ETL流程优化', description: '优化ETL管道性能', assignee: 'lisi', status: 'doing', priority: 'medium', due_date: null, created_by: 'admin', created_at: '2026-05-21T08:00:00Z', updated_at: '2026-05-22T08:00:00Z' },
]

export const workspaceResourceSeeds = [
  { id: 1, workspace_id: 1, resource_type: 'dashboard', resource_id: 1, resource_name: '运营数据看板', shared_by: 'admin', shared_at: '2026-05-20T08:00:00Z' },
]

// 审计日志种子数据
export const auditLogSeeds = [
  { id: 1, module: 'datasource', action: 'post', resource_type: 'DataSource', resource_id: '5', resource_name: 'MySQL-测试库', operator: 'admin', role: 'admin', method: 'POST', path: '/api/v1/datasources/', ip: '10.0.0.1', status: 'success', error_message: '', created_at: '2026-05-25T09:00:00Z' },
  { id: 2, module: 'sync', action: 'run', resource_type: 'SyncTask', resource_id: '1', resource_name: 'MySQL用户全量同步', operator: 'developer', role: 'developer', method: 'POST', path: '/api/v1/sync-tasks/1/execute/', ip: '10.0.0.2', status: 'success', error_message: '', created_at: '2026-05-25T09:30:00Z' },
  { id: 3, module: 'etl', action: 'post', resource_type: 'ETLFlow', resource_id: '4', resource_name: 'Runtime Test', operator: 'admin', role: 'admin', method: 'POST', path: '/api/v1/etl-flows/', ip: '10.0.0.1', status: 'success', error_message: '', created_at: '2026-05-25T10:00:00Z' },
  { id: 4, module: 'etl', action: 'run', resource_type: 'ETLFlow', resource_id: '4', resource_name: 'Runtime Test', operator: 'developer', role: 'developer', method: 'POST', path: '/api/v1/etl-flows/4/run/', ip: '10.0.0.2', status: 'failed', error_message: '画布上存在环路', created_at: '2026-05-25T10:15:00Z' },
  { id: 5, module: 'dashboard', action: 'put', resource_type: 'Dashboard', resource_id: '1', resource_name: '运营数据看板', operator: 'admin', role: 'admin', method: 'PUT', path: '/api/v1/dashboards/1/', ip: '10.0.0.1', status: 'success', error_message: '', created_at: '2026-05-25T11:00:00Z' },
  { id: 6, module: 'workspace', action: 'post', resource_type: 'SharedResource', resource_id: '2', resource_name: 'ETL流程配置', operator: 'developer', role: 'developer', method: 'POST', path: '/api/v1/workspaces/1/resources/', ip: '10.0.0.2', status: 'success', error_message: '', created_at: '2026-05-25T11:30:00Z' },
  { id: 7, module: 'auth', action: 'login', resource_type: 'User', resource_id: '3', resource_name: 'developer', operator: 'developer', role: 'developer', method: 'POST', path: '/api/v1/auth/login/', ip: '10.0.0.2', status: 'success', error_message: '', created_at: '2026-05-25T08:00:00Z' },
  { id: 8, module: 'auth', action: 'login', resource_type: 'User', resource_id: '4', resource_name: 'viewer', operator: 'viewer', role: 'viewer', method: 'POST', path: '/api/v1/auth/login/', ip: '10.0.0.3', status: 'failed', error_message: '用户名或密码错误', created_at: '2026-05-25T08:05:00Z' },
  { id: 9, module: 'datasource', action: 'delete', resource_type: 'DataSource', resource_id: '3', resource_name: 'PG-Monitor', operator: 'admin', role: 'admin', method: 'DELETE', path: '/api/v1/datasources/3/', ip: '10.0.0.1', status: 'success', error_message: '', created_at: '2026-05-25T12:00:00Z' },
  { id: 10, module: 'etl', action: 'put', resource_type: 'ETLFlow', resource_id: '2', resource_name: '订单ETL管道', operator: 'developer', role: 'developer', method: 'PUT', path: '/api/v1/etl-flows/2/', ip: '10.0.0.2', status: 'success', error_message: '', created_at: '2026-05-25T14:00:00Z' },
]
