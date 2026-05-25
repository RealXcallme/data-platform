# Data Management Platform - API接口文档

## 📋 文档信息

**项目**: Data Management Platform
**版本**: 1.0
**创建日期**: 2026-05-24
**状态**: 联调中

---

## 1. 后端已实现的API端点

### 1.1 公告管理 (Announcements)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/v1/announcements/list` | 获取公告列表 | ✅ 已实现 |
| POST | `/api/v1/announcements/` | 创建公告 | ✅ 已实现 |
| POST | `/api/v1/announcements/read-mark` | 标记已读 | ✅ 已实现 |
| POST | `/api/v1/announcements/receipt-confirm` | 确认回执 | ✅ 已实现 |

**后端应用**: `backend/announcements/`

---

### 1.2 审计日志 (Audit)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/v1/audit/logs` | 获取审计日志列表 | ✅ 已实现 |
| POST | `/api/v1/audit/create` | 创建审计日志 | ✅ 已实现 |

**后端应用**: `backend/audit/`

---

### 1.3 执行任务 (Execution)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/v1/execution/tasks` | 获取执行任务列表 | ✅ 已实现 |
| POST | `/api/v1/execution/create` | 创建执行任务 | ✅ 已实现 |

**后端应用**: `backend/execution/`

---

### 1.4 工作流编排 (Orchestration)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/v1/orchestration/workflows` | 获取工作流列表 | ✅ 已实现 |
| POST | `/api/v1/orchestration/workflows/create` | 创建工作流 | ✅ 已实现 |
| GET | `/api/v1/orchestration/workflows/<id>` | 获取工作流详情 | ✅ 已实现 |

**后端应用**: `backend/orchestration/`

---

### 1.5 权限管理 (Permissions)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/v1/permissions/check` | 检查权限 | ✅ 已实现 |
| GET | `/api/v1/permissions/preview` | 权限预览 | ✅ 已实现 |

**后端应用**: `backend/permissions/`

---

## 2. 前端调用的API端点汇总

### 2.1 公告模块

| 方法 | 端点 | 调用位置 | 状态 |
|------|------|----------|------|
| POST | `/api/v1/announcements` | AnnouncementService.js | ⚠️ 后端未配置 |
| GET | `/api/v1/announcements/list` | AnnouncementService.js | ✅ 已对接 |

---

### 2.2 协作模块

| 方法 | 端点 | 调用位置 | 状态 |
|------|------|----------|------|
| GET | `/api/current-user` | CommentThread.vue | ❌ 未实现 |
| GET | `/api/projects/{id}/permissions` | CommentThread.vue | ❌ 未实现 |
| GET | `/api/comments/thread/{threadId}` | CommentThread.vue | ❌ 未实现 |
| POST | `/api/comments` | CommentThread.vue | ❌ 未实现 |
| GET | `/api/users` | CommentThread.vue | ❌ 未实现 |
| PUT | `/api/comments/{id}` | CommentThread.vue | ❌ 未实现 |
| DELETE | `/api/comments/{id}` | CommentThread.vue | ❌ 未实现 |
| GET | `/api/share/{shareId}` | SharingService.js | ❌ 未实现 |
| POST | `/api/share/create` | SharingService.js | ❌ 未实现 |
| DELETE | `/api/share/{shareId}` | SharingService.js | ❌ 未实现 |

---

### 2.3 数据模块

| 方法 | 端点 | 调用位置 | 状态 |
|------|------|----------|------|
| POST | `/api/data/export` | DataExportDialog.vue | ❌ 未实现 |
| GET | `/api/reports/{id}/versions` | VersionComparison.vue | ❌ 未实现 |
| POST | `/api/reports/{id}/rollback` | VersionComparison.vue | ❌ 未实现 |
| POST | `/api/v1/import/upload/` | ImportExportWizard.vue | ❌ 未实现 |
| POST | `/api/v1/import/resolve-conflicts/` | ImportExportWizard.vue | ❌ 未实现 |
| GET | `/api/v1/template-library` | TemplateService.js | ❌ 未实现 |
| POST | `/api/v1/dataset/apply-template` | TemplateService.js | ❌ 未实现 |
| GET | `/api/v1/templates/custom` | TemplateService.js | ❌ 未实现 |
| GET | `/api/v1/datasets/{id}/preview` | PreviewService.js | ❌ 未实现 |

---

### 2.4 分析模块

| 方法 | 端点 | 调用位置 | 状态 |
|------|------|----------|------|
| GET | `/api/v1/lineage/data` | LineageAnalysis.vue | ❌ 未实现 |
| POST | `/api/v1/performance/analyze` | PerformanceAnalyzer.vue | ❌ 未实现 |
| GET | `/api/v1/query-plans/{queryId}` | PerformanceService.js | ❌ 未实现 |
| GET | `/api/v1/dashboard/data` | VisualizationDashboard.vue | ❌ 未实现 |
| GET | `/v1/audit-logs` | InteractiveAnalysis.js | ❌ 未实现 |

---

### 2.5 监控模块

| 方法 | 端点 | 调用位置 | 状态 |
|------|------|----------|------|
| GET | `/api/v1/sync-monitor` | SyncMonitorDashboard.vue | ❌ 未实现 |
| GET | `/api/health-check/sources` | HealthCheckPanel.vue | ❌ 未实现 |
| GET | `/api/health-check/config` | HealthCheckPanel.vue | ❌ 未实现 |
| PUT | `/api/health-check/config` | HealthCheckPanel.vue | ❌ 未实现 |
| GET | `/api/v1/monitoring/heartbeat` | MonitoringService.js | ❌ 未实现 |
| GET | `/api/v1/monitoring/logs` | MonitoringService.js | ❌ 未实现 |
| GET | `/api/v1/monitoring/archive` | MonitoringService.js | ❌ 未实现 |

---

### 2.6 安全模块

| 方法 | 端点 | 调用位置 | 状态 |
|------|------|----------|------|
| GET | `/api/v1/organization/structure` | DepartmentIsolation.vue | ❌ 未实现 |
| POST | `/api/v1/policy/save` | DepartmentIsolation.vue | ❌ 未实现 |
| GET | `/api/v1/organization-tree` | IsolationService.js | ❌ 未实现 |
| GET | `/api/v1/users/{userId}/permissions` | IsolationService.js | ❌ 未实现 |
| GET | `/api/permissions/v1/{userId}/check` | DataBindingService.js | ❌ 未实现 |
| POST | `/api/v1/approvals` | AuthorizationService.js | ❌ 未实现 |

---

### 2.7 通知模块

| 方法 | 端点 | 调用位置 | 状态 |
|------|------|----------|------|
| POST | `/api/v1/alert/notify/dingtalk/test` | AlertNotificationConfig.vue | ❌ 未实现 |
| POST | `/api/v1/alert/notify/wechat/test` | AlertNotificationConfig.vue | ❌ 未实现 |
| POST | `/api/v1/alert/notify/email/test` | AlertNotificationConfig.vue | ❌ 未实现 |
| PUT | `/api/v1/alert/notify/configurations` | AlertNotificationConfig.vue | ❌ 未实现 |

---

### 2.8 调度模块

| 方法 | 端点 | 调用位置 | 状态 |
|------|------|----------|------|
| GET | `/api/v1/schedule/tasks` | ScheduleService.js | ❌ 未实现 |
| GET | `/api/v1/schedule/history` | ScheduleService.js | ❌ 未实现 |
| POST | `/api/v1/schedule/tasks/{id}/retry` | ScheduleService.js | ❌ 未实现 |

---

### 2.9 其他

| 方法 | 端点 | 调用位置 | 状态 |
|------|------|----------|------|
| GET | `/api/execution/tasks` | ExecutionView.vue | ❌ 未实现 |
| GET | `/api/v1/lineage/metadata/scan` | LineageService.js | ❌ 未实现 |
| GET | `/api/hierarchies/{dimensionId}` | HierarchyService.js | ❌ 未实现 |
| GET | `/api/v1/rollback-logs` | BatchService.js | ❌ 未实现 |

---

## 3. API统计

| 类别 | 已实现 | 未实现 | 总计 |
|------|--------|--------|------|
| 公告模块 | 4 | 1 | 5 |
| 协作模块 | 0 | 9 | 9 |
| 数据模块 | 0 | 9 | 9 |
| 分析模块 | 0 | 5 | 5 |
| 监控模块 | 0 | 7 | 7 |
| 安全模块 | 0 | 6 | 6 |
| 通知模块 | 0 | 4 | 4 |
| 调度模块 | 0 | 3 | 3 |
| 其他 | 0 | 4 | 4 |
| **总计** | **4** | **52** | **56** |

---

## 4. 发现的问题

### 4.1 严重问题

1. **API路径不一致**
   - 前端使用: `/api/v1/*`
   - 后端定义: `/api/v1/{app}/*`
   - 导致部分路径无法匹配

2. **后端路由未完整配置**
   - 只有5个Django应用配置了URL路由
   - 前端调用的52个端点未在后端实现

3. **CORS配置缺失**
   - Django未配置CORS中间件
   - 前后端分离部署时会出现跨域问题

4. **API版本不统一**
   - 部分使用 `/api/v1/`
   - 部分使用 `/api/`
   - 部分使用 `/v1/`

### 4.2 中等问题

1. **前端API客户端配置不一致**
   - AnnouncementService: baseURL = '/api/v1'
   - request.js: baseURL = 'http://127.0.0.1:8000/api'
   - 部分组件直接使用绝对URL

2. **认证机制不统一**
   - 部分使用JWT Bearer Token
   - 部分无认证头

### 4.3 轻微问题

1. **错误处理不一致**
   - 部分返回HTTP状态码
   - 部分返回自定义错误码

---

## 5. 解决方案建议

### 5.1 短期方案（立即实施）

1. **配置Django CORS中间件**
   - 安装 `django-cors-headers`
   - 配置允许的源

2. **统一前端API客户端**
   - 创建统一的API配置
   - 使用相对路径，通过Vite代理转发

3. **添加缺失的后端路由**
   - 为前端需要的端点创建占位视图
   - 返回标准化的响应格式

### 5.2 中期方案（本周完成）

1. **完善后端API实现**
   - 实现所有声明的API端点
   - 添加数据验证和错误处理

2. **统一认证机制**
   - 实现JWT认证
   - 配置统一的认证中间件

3. **添加API文档**
   - 使用Swagger/OpenAPI
   - 生成交互式文档

### 5.3 长期方案（后续迭代）

1. **API版本管理**
   - 统一使用 `/api/v1/` 前缀
   - 添加版本控制策略

2. **完善测试**
   - 添加单元测试
   - 添加集成测试

3. **性能优化**
   - 添加缓存机制
   - 优化查询性能

---

## 6. 联调测试计划

### Phase 1: 基础配置 ✅
- [x] 梳理前后端API端点
- [ ] 配置Django CORS
- [ ] 配置前端代理
- [ ] 测试基础连接

### Phase 2: 已有API测试 ✅
- [ ] 测试公告模块API
- [ ] 测试审计日志API
- [ ] 测试执行任务API
- [ ] 测试编排模块API
- [ ] 测试权限API

### Phase 3: 新增API开发
- [ ] 开发协作模块API
- [ ] 开发数据模块API
- [ ] 开发其他模块API

### Phase 4: 联调测试
- [ ] 端到端测试
- [ ] 性能测试
- [ ] 安全测试

---

## 7. 下一步行动

1. **立即执行**:
   - 配置Django CORS
   - 配置前端代理
   - 测试公告模块API

2. **本周任务**:
   - 实现所有缺失的API端点
   - 完成Phase 2的所有测试

3. **后续计划**:
   - 完善API文档
   - 添加自动化测试

---

**文档版本**: 1.0
**最后更新**: 2026-05-24
**维护人**: Development Team
