# 大数据协同管理系统

生产级 ETL、数据集成与协同分析平台，提供可视化管道设计器、多源数据同步、RBAC 细粒度权限控制、全链路审计追踪及实时监控。

---

## 架构概览

```
                   ┌──────────────┐
                   │    Nginx     │
                   │     :80      │
                   └───┬─────┬────┘
                       │     │
            ┌──────────┘     └──────────┐
            ▼                           ▼
     ┌──────────────┐          ┌──────────────┐
     │   Frontend   │          │   Backend    │
     │    Vue 3     │          │   Django 5   │
     └──────────────┘          └──┬───┬───┬──┘
                                  │   │   │
                       ┌──────────┘   │   └──────────┐
                       ▼              ▼              ▼
                ┌──────────┐  ┌──────────┐  ┌──────────────┐
                │PostgreSQL│  │  Redis   │  │  Prometheus  │
                │   14     │  │  6.2     │  │  + Grafana   │
                └──────────┘  └──────────┘  └──────────────┘
```

---

## 核心功能

| 模块 | 说明 |
|------|------|
| **数据源管理** | 多源连接（MySQL/PostgreSQL），密码加密，连接测试，健康检查 |
| **同步任务** | 全量/增量数据同步，调度配置，执行触发与状态跟踪 |
| **执行监控** | 执行记录、耗时统计、趋势分析，实时状态轮询 |
| **ETL 流程** | 可视化管道设计器（Vue Flow），画布拖拽，拓扑排序执行引擎 |
| **数据治理** | 清洗模板、资源配额、报表版本、可视化分析 |
| **字段血缘** | 端到端字段级数据血缘追踪 |
| **监控告警** | Prometheus 指标采集，Grafana 面板，系统健康检查 |
| **通知系统** | 钉钉/微信/邮件多渠道通知 |
| **任务调度** | Cron 定时调度，失败重试机制 |
| **分析看板** | 仪表板构建器，Widget 组件，数据可视化（ECharts） |
| **工作空间** | 团队协作，成员管理，资源共享，任务分配，评论 |
| **公告管理** | 公告发布/撤回，已读回执，我的公告 |
| **权限管理** | JWT 认证，RBAC 角色权限（admin/developer/viewer），细粒度权限矩阵 |
| **访问控制** | 部门隔离策略，资源访问规则 |
| **审计日志** | 全链路追踪（trace_id），操作日志，API 性能监控 |
| **安全** | XSS/Clickjacking/HSTS 防护，CSRF 保护，Token 黑名单 |

---

## 技术栈

| 层级 | 技术 |
|------|------|
| **前端** | Vue 3.4 / Element Plus 2.5 / Pinia 2.1 / Vue Router 4.6 |
| **可视化** | Vue Flow 1.48 / ECharts 6.1 / vue-echarts 8 |
| **后端** | Django 5.0+ / Django REST Framework 3.14+ |
| **认证** | SimpleJWT 5.3+ (Access 2h / Refresh 7d / Rotation + Blacklist) |
| **API 文档** | drf-spectacular 0.27+ (OpenAPI 3.0 / Swagger / ReDoc) |
| **数据库** | PostgreSQL 14 (生产) / SQLite (开发) |
| **缓存** | Redis 6.2 |
| **任务队列** | Celery 5.4+ |
| **监控** | Prometheus + Grafana + django-prometheus |
| **容器** | Docker / Docker Compose / Nginx |
| **测试** | pytest 8+ / pytest-django / Vitest 2+ |
| **代码检查** | ESLint / vue-cli-service lint |

---

## 环境要求

### 本地开发

| 依赖 | 最低版本 |
|------|----------|
| Python | 3.11+ |
| Node.js | 18+ |
| npm | 9+ |
| SQLite | 内置 |

### 生产部署

| 依赖 | 说明 |
|------|------|
| PostgreSQL | 14 |
| Redis | 6.2 |
| Docker | 24+ / Docker Compose v2 |
| Nginx | 1.18+ |

---

## 快速开始

### 本地开发

```bash
# 1. 启动后端
cd backend
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
export DJANGO_SUPERUSER_USERNAME=admin DJANGO_SUPERUSER_PASSWORD=<your-password> DJANGO_SUPERUSER_EMAIL=admin@local.dev
python create_admin.py
python manage.py runserver 127.0.0.1:8000

# 2. 启动前端（新终端）
cd frontend
npm install
npm run dev                                      # http://localhost:8082
```

访问 http://localhost:8082 使用刚创建的管理员账号登录。

前端已通过 `vue.config.js` 配置 `/api` 代理到 `http://127.0.0.1:8000`，开箱即用。

### 生产部署

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env，修改 SECRET_KEY / POSTGRES_PASSWORD / ALLOWED_HOSTS

# 2. 启动全部服务
docker compose -f docker-compose.production.yml up --build -d

# 3. 创建管理员
docker compose -f docker-compose.production.yml exec backend python manage.py createsuperuser

# 4. 验证
curl http://localhost/health/
```

### 监控栈（可选）

```bash
docker compose -f docker-compose.monitoring.yml up -d
# Grafana → http://localhost:3000 (admin / admin)
# Prometheus → http://localhost:9090
```

---

## API 概览

20+ Django 应用，100+ RESTful 端点，统一 JSON 响应格式：

```json
{"code": 200, "message": "Success", "data": {...}}
```

| 模块 | 前缀 | 说明 |
|------|------|------|
| 认证 | `/api/v1/auth/` | 登录、Token 刷新、用户信息、登出 |
| 数据源 | `/api/v1/datasources/` | 连接管理、测试、健康检查 |
| 同步任务 | `/api/v1/sync-tasks/` | 配置、启用/禁用、手动执行、历史 |
| 执行监控 | `/api/v1/executions/` | 执行记录、统计、趋势 |
| ETL 流程 | `/api/v1/etl-flows/` | 流程 CRUD、验证、设计 |
| ETL 运行 | `/api/v1/etl-runs/` | 运行触发、详情、画布状态 |
| 分析看板 | `/api/v1/dashboards/` | 仪表板管理 |
| Widget | `/api/v1/widgets/` | 图表组件详情与数据 |
| 工作空间 | `/api/v1/workspaces/` | 协作空间管理 |
| 协作 | `/api/` | 任务、成员、资源、评论 |
| 数据分析 | `/api/v1/data/` | 数据查询、导出 |
| 血缘分析 | `/api/v1/analysis/` | 字段血缘、性能分析 |
| 系统监控 | `/api/v1/monitoring/` | 健康检查、系统指标 |
| 安全 | `/api/v1/security/` | 组织、凭证管理 |
| 调度 | `/api/v1/schedules/` | Cron 定时任务 |
| 通知 | `/api/v1/notifications/` | 告警通知配置 |
| 部门隔离 | `/api/v1/department-isolation-policies/` | 数据隔离策略 |
| 资源访问 | `/api/v1/resource-access-rules/` | 访问规则控制 |
| 公告 | `/api/v1/announcements/` | 公告发布、已读回执 |
| 审计 | `/api/v1/audit-logs/` | 操作日志查询 |
| 健康 | `/health/` | 系统健康检查 |
| 指标 | `/metrics/` | Prometheus 指标 |

**在线文档**：[Swagger UI](http://localhost:8000/api/docs/swagger/) · [ReDoc](http://localhost:8000/api/docs/redoc/) · [OpenAPI Schema](http://localhost:8000/api/schema/)

---

## 权限体系 (RBAC)

本系统实现了完整的四阶段 RBAC 权限治理，提供三级角色模型：

| 角色 | 权限范围 | 说明 |
|------|----------|------|
| **admin** | 全部权限 | 超级管理员，可访问所有模块和操作 |
| **developer** | 除删除/审计外的全权限 | 开发人员，可创建/编辑，不可删除生产资源 |
| **viewer** | 仅查看 + 评论 | 观察员，只读访问，可发表评论 |

### 权限矩阵

| 操作 | 权限码 | admin | developer | viewer |
|------|--------|:-----:|:---------:|:------:|
| 查看数据源 | `datasource:view` | ✅ | ✅ | ✅ |
| 创建数据源 | `datasource:create` | ✅ | ✅ | ❌ |
| 删除数据源 | `datasource:delete` | ✅ | ❌ | ❌ |
| 同步任务执行 | `sync:execute` | ✅ | ✅ | ❌ |
| ETL 运行 | `etl:run` | ✅ | ✅ | ❌ |
| 工作空间评论 | `workspace:comment` | ✅ | ✅ | ✅ |
| 工作空间删除 | `workspace:delete` | ✅ | ❌ | ❌ |
| 审计日志 | `audit:view` | ✅ | ❌ | ❌ |
| 系统设置 | 仅 admin | ✅ | ❌ | ❌ |

权限框架统一使用 `PermissionMixin`（Django 普通 View）和 `RBACPermission`（DRF），不再有任何散落的 `if not has_permission(...)` 检查。

---

## 项目结构

```
├── backend/                           # Django 后端
│   ├── config/                        #   项目配置 (settings / urls / wsgi / asgi)
│   │   └── settings/
│   │       ├── base.py                #     基础配置（所有环境共用）
│   │       ├── development.py         #     开发环境
│   │       └── production.py          #     生产环境
│   ├── access_control/                #   访问控制（部门隔离策略 / 资源访问规则）
│   ├── analysis/                      #   数据分析（血缘 / 性能）
│   ├── analytics/                     #   分析看板（仪表板 / Widget）
│   ├── announcements/                 #   公告管理
│   ├── audit/                         #   审计日志 + 中间件
│   ├── auth_api/                      #   JWT 认证（登录 / 刷新 / 登出）
│   ├── collaboration/                 #   协作模块（工作空间 / 任务 / 成员 / 资源 / 评论）
│   ├── common/                        #   通用工具（响应 / 中间件 / Mixin）
│   ├── data/                          #   数据源管理（连接 / 测试 / 健康检查）
│   ├── etl/                           #   ETL 流程（设计器 / 运行引擎 / 调度器）
│   ├── execution/                     #   执行监控
│   ├── monitoring/                    #   系统监控
│   ├── notification/                  #   通知服务
│   ├── permissions/                   #   权限管理（常量 / 装饰器 / DRF 权限类）
│   ├── schedule/                      #   任务调度
│   ├── security/                      #   安全模块
│   ├── sync/                          #   同步任务 + 执行监控
│   ├── tests/                         #   测试套件（290 tests）
│   ├── logs/                          #   日志目录
│   ├── manage.py                      #   Django CLI
│   ├── requirements.txt               #   Python 依赖
│   ├── Dockerfile                     #   后端容器
│   ├── .env.example                   #   环境变量模板
│   └── create_admin.py                #   初始化管理员脚本
│
├── frontend/                          # Vue 3 前端
│   ├── src/
│   │   ├── components/                #     公共组件
│   │   ├── composables/               #     组合式函数
│   │   ├── config/                    #     配置（菜单 / 路由映射）
│   │   ├── layouts/                   #     布局组件
│   │   ├── router/                    #     路由（角色守卫 + 懒加载）
│   │   ├── services/                  #     API 服务层（21 个模块）
│   │   ├── stores/                    #     Pinia 状态管理
│   │   ├── styles/                    #     全局样式（SCSS）
│   │   ├── utils/                     #     工具函数（权限 / 请求 / 错误处理）
│   │   └── views/                     #     页面视图（35+ 组件）
│   ├── __tests__/                     #     前端测试
│   ├── public/                        #     静态资源
│   ├── vue.config.js                  #     Vue CLI 配置（代理 / 构建）
│   ├── Dockerfile                     #     前端容器
│   └── package.json                   #     Node 依赖
│
├── docs/                              # 技术文档
├── nginx/nginx.conf                   # Nginx 反向代理配置
├── prometheus.yml                     # Prometheus 采集配置
├── docker-compose.production.yml      # 生产 Docker 编排
├── docker-compose.monitoring.yml      # 监控 Docker 编排
├── .env.example                       # 环境变量模板
├── LICENSE                            # MIT 许可证
└── README.md                          # 本文件
```

---

## 环境变量

```bash
cp .env.example .env                  # 复制模板并编辑
```

| 变量 | 说明 | 示例 |
|------|------|------|
| `DJANGO_SETTINGS_MODULE` | 配置模块路径 | `config.settings.production` |
| `SECRET_KEY` | Django 密钥（必填，生产无值抛错） | 64 位随机字符串 |
| `DEBUG` | 调试模式 | `False`（生产） |
| `ALLOWED_HOSTS` | 允许域名（逗号分隔） | `localhost,example.com` |
| `DATABASE_TYPE` | 数据库类型 | `postgres` 或 `sqlite` |
| `POSTGRES_DB` | 数据库名 | `datamanagement` |
| `POSTGRES_USER` | 数据库用户 | `dmpuser` |
| `POSTGRES_PASSWORD` | 数据库密码 | 强密码 |
| `POSTGRES_HOST` | 数据库主机 | `localhost` |
| `POSTGRES_PORT` | 数据库端口 | `5432` |
| `REDIS_HOST` | Redis 主机 | `localhost` |
| `REDIS_PORT` | Redis 端口 | `6379` |
| `CORS_ALLOWED_ORIGINS` | 跨域白名单 | `http://localhost:8082,https://your.domain` |
| `CELERY_BROKER_URL` | Celery 消息队列 | `redis://localhost:6379/1` |
| `CELERY_RESULT_BACKEND` | Celery 结果后端 | `redis://localhost:6379/2` |
| `VUE_APP_API_URL` | 前端 API 地址（仅 Docker） | `http://backend:8000` |
| `SECURE_SSL_REDIRECT` | HTTPS 强制跳转 | `True` |
| `EMAIL_BACKEND` | 邮件后端 | `django.core.mail.backends.smtp.EmailBackend` |

---

## 测试

```bash
# 后端全量测试（290 tests）
cd backend
python manage.py test --verbosity=1

# 运行指定测试套件
python manage.py test tests.test_rbac
python manage.py test tests.test_sync
python manage.py test tests.test_execution
python manage.py test tests.test_access_control_permissions
python manage.py test tests.test_drf_permissions
python manage.py test tests.test_permission_migration

# 前端测试
cd frontend
npm run test                                 # Vitest

# 前端代码检查
npm run lint                                 # ESLint
```

---

## 常用命令

### 后端

```bash
# 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建管理员
python manage.py createsuperuser

# 收集静态文件
python manage.py collectstatic --noinput

# 生成 API Schema
python manage.py spectacular --file schema.yml

# Celery Worker
celery -A config worker -l info -P gevent

# Celery Beat
celery -A config beat -l info

# 生产启动（Gunicorn）
gunicorn config.wsgi:application -w 4 -b 0.0.0.0:8000
```

### 前端

```bash
npm run dev                                   # 开发服务器（localhost:8082）
npm run build                                 # 生产构建 → dist/
```

---

## 文档索引

| 文档 | 内容 |
|------|------|
| [后端开发](docs/backend.md) | API 模块、目录结构、设计模式 |
| [前端开发](docs/frontend.md) | 组件体系、Mock 模式、性能优化 |
| [认证授权](docs/auth.md) | JWT 生命周期、RBAC 权限模型、Token 刷新 |
| [运行时引擎](docs/runtime.md) | ETL 执行流程、拓扑排序、Dispatcher/Executor |
| [监控运维](docs/monitoring.md) | Prometheus 指标、Grafana 面板、告警配置 |
| [部署指南](docs/deployment.md) | Docker 部署、环境变量、CI/CD |
| [云部署](docs/cloud-deployment.md) | Ubuntu 生产环境完整部署流程 |
| [API 参考](docs/api.md) | 完整接口文档与请求/响应示例 |
| [API 日志](docs/API_LOGGING_README.md) | 请求追踪、日志轮转、性能监控 |
| [前端测试](frontend/TEST_GUIDE.md) | Vitest 组件/工具函数测试指南 |

---

## 常见问题

### 后端

**端口冲突？**
```bash
python manage.py runserver 127.0.0.1:8001    # 改用其他端口
# 同时修改 frontend/vue.config.js 中 proxy target
```

**前端 API 返回 401 / 403？**
- 确认后端 Django 已启动
- 确认登录后 `localStorage` 中有 `token` 和 `auth_role`
- 检查 `frontend/vue.config.js` 中代理目标端口与后端一致
- 未登录状态下访问受保护接口会返回 403（RBAC 预期行为）

**数据库切换？**
- 编辑 `.env` 中 `DATABASE_TYPE=sqlite`（本地开发）
- 生产环境设置 `DATABASE_TYPE=postgres` 并配置 PostgreSQL 连接参数

**邮件测试无输出？**
- 默认使用控制台后端（`django.core.mail.backends.console.EmailBackend`）
- 邮件内容打印到后端 stdout
- 生产环境在 `.env` 中配置 SMTP 参数

**监控指标 `unavailable`？**
```bash
pip install psutil                            # 可选系统指标采集
```

---

## 贡献指南

### 分支策略

```
main            # 生产分支（只接受 PR）
├── develop     # 开发分支
│   ├── feature/xxx
│   ├── fix/xxx
│   └── release/x.x.x
```

### 提交规范

```
feat: 新增数据血缘分析功能
fix: 修复数据源密码加密异常
refactor: 重构权限框架为统一 RBACPermission
test: 新增 collaboration 模块权限测试
docs: 更新 API 文档
```

### 开发流程

1. Fork 项目并创建特性分支：`git checkout -b feature/your-feature`
2. 编写代码，确保通过测试：`python manage.py test && npm run lint && npm run build`
3. 提交代码：`git commit -m 'feat: 你的功能描述'`
4. 推送分支：`git push origin feature/your-feature`
5. 创建 Pull Request 到 `develop` 分支
6. PR 通过 CI 后合并

### 代码规范

- **Python**: PEP 8，使用 `flake8` / `pylint` 检查
- **Vue/Vite**: ESLint + vue3-essential 规则
- **测试**: 新功能必须包含测试，后端使用 Django TestCase，前端使用 Vitest
- **权限**: 所有新 API 必须通过 `PermissionMixin` 或 `RBACPermission` 添加权限检查

---

## 安全

### 已实施的安全措施

- ✅ JWT Token 轮转与黑名单
- ✅ 数据源密码 Fernet 加密
- ✅ X-Role 头不信任（无法伪造角色）
- ✅ 未认证请求默认拒绝（DRF `IsAuthenticated` + PermissionMixin）
- ✅ XSS / Clickjacking / MIME Sniffing 防护头
- ✅ HSTS (31536000s + subdomains + preload)
- ✅ CORS 白名单模式（生产环境）
- ✅ Session Cookie / CSRF Cookie Secure
- ✅ HTTPS 强制跳转（生产环境可配置）
- ✅ 审计日志全链路 trace_id 追踪

### 生产环境安全检查清单

```bash
# 确认以下环境变量已正确设置
DEBUG=False
SECRET_KEY=<随机64位字符串>
ALLOWED_HOSTS=<你的域名>
CORS_ALLOWED_ORIGINS=https://<你的前端域名>
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

---

## License

本项目基于 MIT License 开源。详见 [LICENSE](LICENSE) 文件。

---

**最后更新**: 2026-05-28 · **版本**: v1.0.0-rc1 · **测试状态**: 290 tests OK
