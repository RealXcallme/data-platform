# Data Management Platform - API接口文档

## 📋 文档信息

**项目**: Data Management Platform
**版本**: 2.0
**创建日期**: 2026-05-24
**更新日期**: 2026-07-01
**状态**: ✅ 全部完成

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

### 1.6 协作模块 (Collaboration)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/current-user` | 获取当前用户 | ✅ 已实现 |
| GET | `/api/projects/{id}/permissions` | 获取项目权限 | ✅ 已实现 |
| GET | `/api/comments/thread/{threadId}` | 获取评论列表 | ✅ 已实现 |
| POST | `/api/comments` | 创建评论 | ✅ 已实现 |
| GET | `/api/users` | 获取用户列表 | ✅ 已实现 |
| PUT | `/api/comments/{id}` | 更新评论 | ✅ 已实现 |
| DELETE | `/api/comments/{id}` | 删除评论 | ✅ 已实现 |
| GET | `/api/share/{shareId}` | 获取分享详情 | ✅ 已实现 |
| POST | `/api/share/create` | 创建分享 | ✅ 已实现 |
| DELETE | `/api/share/{shareId}` | 删除分享 | ✅ 已实现 |

**后端应用**: `backend/collaboration/`

---

### 1.7 数据模块 (Data)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| POST | `/api/v1/data/export` | 导出数据 | ✅ 已实现 |
| GET | `/api/v1/data/versions/<report_id>` | 获取版本列表 | ✅ 已实现 |
| POST | `/api/v1/data/versions/<report_id>` | 回滚到指定版本 | ✅ 已实现 |
| POST | `/api/v1/data/import/upload` | 上传数据文件 | ✅ 已实现 |
| POST | `/api/v1/data/import/resolve-conflicts` | 解决导入冲突 | ✅ 已实现 |
| GET | `/api/v1/data/templates/library` | 获取模板库 | ✅ 已实现 |
| POST | `/api/v1/data/templates/apply` | 应用模板到数据集 | ✅ 已实现 |
| GET | `/api/v1/data/templates/custom` | 获取自定义模板 | ✅ 已实现 |
| GET | `/api/v1/data/preview/<dataset_id>` | 预览数据集 | ✅ 已实现 |

**后端应用**: `backend/data/`

---

### 1.8 分析模块 (Analysis)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/v1/analysis/lineage/data` | 获取血缘关系数据 | ✅ 已实现 |
| GET | `/api/v1/analysis/lineage/metadata/scan` | 元数据扫描 | ✅ 已实现 |
| POST | `/api/v1/analysis/performance/analysis` | 分析查询性能 | ✅ 已实现 |
| GET | `/api/v1/analysis/query-plan/<query_id>` | 获取查询执行计划 | ✅ 已实现 |
| GET | `/api/v1/analysis/dashboard/data` | 获取仪表板数据 | ✅ 已实现 |
| GET | `/api/v1/analysis/audit/logs` | 获取审计日志 | ✅ 已实现 |

**后端应用**: `backend/analysis/`

---

### 1.9 监控模块 (Monitoring)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/v1/monitoring/sync/monitor` | 获取同步监控数据 | ✅ 已实现 |
| GET | `/api/v1/monitoring/health-check/sources` | 检查数据源健康状态 | ✅ 已实现 |
| GET | `/api/v1/monitoring/health-check/config` | 获取健康检查配置 | ✅ 已实现 |
| PUT | `/api/v1/monitoring/health-check/config` | 更新健康检查配置 | ✅ 已实现 |
| GET | `/api/v1/monitoring/system/heartbeat` | 获取系统心跳 | ✅ 已实现 |
| GET | `/api/v1/monitoring/system/logs` | 获取监控日志 | ✅ 已实现 |
| GET | `/api/v1/monitoring/logs/archive` | 获取归档日志 | ✅ 已实现 |

**后端应用**: `backend/monitoring/`

---

### 1.10 安全模块 (Security)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/v1/security/organization/structure` | 获取组织结构 | ✅ 已实现 |
| POST | `/api/v1/security/policy/save` | 保存安全策略 | ✅ 已实现 |
| GET | `/api/v1/security/organization/tree` | 获取组织树 | ✅ 已实现 |
| GET | `/api/v1/security/user/<user_id>/permissions` | 获取用户权限 | ✅ 已实现 |
| GET | `/api/v1/security/user/<user_id>/check-permission` | 检查用户权限 | ✅ 已实现 |
| POST | `/api/v1/security/approval/request` | 创建审批请求 | ✅ 已实现 |

**后端应用**: `backend/security/`

---

### 1.11 通知模块 (Notification)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| POST | `/api/v1/notification/dingtalk/test` | 测试钉钉通知 | ✅ 已实现 |
| POST | `/api/v1/notification/wechat/test` | 测试微信通知 | ✅ 已实现 |
| POST | `/api/v1/notification/email/test` | 测试邮件通知 | ✅ 已实现 |
| PUT | `/api/v1/notification/config` | 更新通知配置 | ✅ 已实现 |

**后端应用**: `backend/notification/`

---

### 1.12 调度模块 (Schedule)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/v1/schedule/tasks` | 获取调度任务列表 | ✅ 已实现 |
| GET | `/api/v1/schedule/history` | 获取任务执行历史 | ✅ 已实现 |
| POST | `/api/v1/schedule/task/<task_id>/retry` | 重试失败任务 | ✅ 已实现 |

**后端应用**: `backend/schedule/`

---

### 1.13 其他模块 (Main)

| 方法 | 端点 | 功能 | 状态 |
|------|------|------|------|
| GET | `/api/execution/tasks` | 获取执行任务 | ✅ 已实现 |
| GET | `/api/hierarchies/<dimension_id>` | 获取维度层级结构 | ✅ 已实现 |
| GET | `/api/rollback-logs` | 获取回滚日志 | ✅ 已实现 |

**后端应用**: `backend/main/`

---

## 2. API统计

| 类别 | 端点数 | 状态 |
|------|--------|------|
| 公告模块 | 4 | ✅ 全部完成 |
| 审计模块 | 2 | ✅ 全部完成 |
| 执行模块 | 2 | ✅ 全部完成 |
| 编排模块 | 3 | ✅ 全部完成 |
| 权限模块 | 2 | ✅ 全部完成 |
| 协作模块 | 9 | ✅ 全部完成 |
| 数据模块 | 9 | ✅ 全部完成 |
| 分析模块 | 6 | ✅ 全部完成 |
| 监控模块 | 7 | ✅ 全部完成 |
| 安全模块 | 6 | ✅ 全部完成 |
| 通知模块 | 4 | ✅ 全部完成 |
| 调度模块 | 3 | ✅ 全部完成 |
| 其他模块 | 3 | ✅ 全部完成 |
| **总计** | **60** | **✅ 全部完成** |

---

## 3. 技术栈

### 3.1 后端技术栈

- **框架**: Django 6.0 + Django REST Framework
- **语言**: Python 3.11
- **数据库**: PostgreSQL 14
- **缓存**: Redis 6.2
- **Web服务器**: Gunicorn

### 3.2 前端技术栈

- **框架**: Vue.js 3
- **构建工具**: Vite
- **语言**: JavaScript/TypeScript
- **HTTP客户端**: Axios

### 3.3 部署技术栈

- **容器化**: Docker
- **容器编排**: Docker Compose
- **Web服务器**: Nginx 1.18
- **SSL/TLS**: Let's Encrypt

---

## 4. API响应格式

### 4.1 成功响应

```json
{
  "code": 200,
  "message": "Success message",
  "data": {
    "key": "value"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 4.2 创建成功响应

```json
{
  "code": 201,
  "message": "Resource created successfully",
  "data": {
    "id": "resource_id",
    "name": "Resource Name"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### 4.3 错误响应

```json
{
  "code": 400,
  "message": "Error description",
  "errors": [
    {
      "field": "field_name",
      "message": "Validation error message"
    }
  ],
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

## 5. HTTP状态码

| 状态码 | 含义 | 使用场景 |
|--------|------|----------|
| 200 | OK | 成功获取资源 |
| 201 | Created | 成功创建资源 |
| 400 | Bad Request | 请求参数错误 |
| 401 | Unauthorized | 未认证 |
| 403 | Forbidden | 无权限 |
| 404 | Not Found | 资源不存在 |
| 500 | Internal Server Error | 服务器错误 |

---

## 6. CORS配置

已配置CORS中间件，支持跨域请求：

```python
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
    'http://localhost:8080',
    'http://127.0.0.1:8080',
]
```

---

## 7. 部署说明

### 7.1 Docker Compose部署

```bash
# 复制环境配置文件
cp .env.example .env

# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 7.2 环境变量配置

详细配置请参考 `.env.example` 文件。

### 7.3 数据库迁移

```bash
# 进入backend容器
docker-compose exec backend bash

# 运行数据库迁移
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser

# 收集静态文件
python manage.py collectstatic
```

---

## 8. 测试

### 8.1 单元测试

```bash
# 运行所有测试
python manage.py test

# 运行特定应用的测试
python manage.py test data

# 生成测试覆盖报告
coverage run manage.py test
coverage report
```

### 8.2 API测试

```bash
# 使用测试脚本
python test_api.py

# 使用协作模块测试
python test_collaboration.py

# 运行快速测试
python simple_test.py
```

---

## 9. 性能优化

### 9.1 数据库优化

- 使用 `select_related` 减少查询次数
- 添加必要的索引
- 使用分页避免大数据量查询

### 9.2 缓存策略

- Redis缓存热点数据
- 合理设置缓存过期时间
- 使用缓存预热

### 9.3 Nginx优化

- 启用gzip压缩
- 配置静态资源缓存
- 启用HTTP/2

---

## 10. 安全措施

### 10.1 认证授权

- JWT Token认证
- 权限验证中间件
- CSRF保护

### 10.2 数据保护

- 敏感数据加密存储
- 日志脱敏处理
- SQL注入防护

### 10.3 CORS配置

- 开发环境: 允许所有源
- 生产环境: 指定具体域名

---

**文档版本**: 2.0
**最后更新**: 2026-07-01
**维护人**: Development Team
