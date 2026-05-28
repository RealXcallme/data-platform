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

## 快速开始

### 本地开发

```bash
# 后端
cd backend
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000

# 前端（新终端）
cd frontend
npm install
npm run dev                       # http://localhost:8082
```

前端已通过 `vue.config.js` 配置 `/api` 代理到 `http://127.0.0.1:8000`。

### Docker 生产部署

```bash
# 1. 配置环境
cp .env.example .env
# 编辑 .env，修改 SECRET_KEY / POSTGRES_PASSWORD / ALLOWED_HOSTS

# 2. 构建并启动
docker compose -f docker-compose.production.yml build
docker compose -f docker-compose.production.yml up -d

# 3. 创建管理员
docker compose -f docker-compose.production.yml exec backend python manage.py createsuperuser

# 4. 验证
curl http://localhost/health/
```

### 监控栈（可选）

```bash
docker compose -f docker-compose.monitoring.yml up -d
# Grafana  → http://localhost:3000
# Prometheus → http://localhost:9090
```

> 首次登录 Grafana 使用 `admin` / 环境变量 `GRAFANA_PASSWORD` 的值（默认 `changeme`）。

---

## 项目结构

```
├── backend/                    # Django 后端
│   ├── config/                 #   项目配置
│   │   ├── settings/
│   │   │   ├── base.py         #     基础配置
│   │   │   ├── development.py  #     开发环境
│   │   │   └── production.py   #     生产环境
│   │   ├── urls.py             #     URL 路由
│   │   └── exception_handler.py #   401/403 统一转换
│   ├── auth_api/               #   JWT 认证
│   ├── data/                   #   数据源管理
│   ├── sync/                   #   同步任务
│   ├── etl/                    #   ETL 流程
│   ├── collaboration/          #   协作模块
│   ├── analytics/              #   分析看板
│   ├── audit/                  #   审计日志
│   ├── common/                 #   通用工具
│   ├── permissions/            #   权限管理
│   └── tests/                  #   测试套件
│
├── frontend/                   # Vue 3 前端
│   ├── src/
│   │   ├── components/         #     公共组件
│   │   ├── layouts/            #     布局
│   │   ├── router/             #     路由 + 角色守卫
│   │   ├── services/           #     API 服务层
│   │   ├── stores/             #     Pinia 状态
│   │   └── views/              #     页面视图
│   └── vue.config.js           #     Vue CLI 配置
│
├── nginx/nginx.conf            # Nginx 反向代理
├── docker-compose.production.yml
├── docker-compose.monitoring.yml
├── .env.example
├── LICENSE
└── README.md
```

---

## API 概览

| 模块 | 前缀 | 说明 |
|------|------|------|
| 认证 | `/api/v1/auth/` | 登录、Token 刷新、用户信息、登出 |
| 数据源 | `/api/v1/datasources/` | 连接管理、测试、健康检查 |
| 同步任务 | `/api/v1/sync-tasks/` | 配置、启用/禁用、手动执行 |
| 执行监控 | `/api/v1/executions/` | 执行记录、统计、趋势 |
| ETL 流程 | `/api/v1/etl-flows/` | 流程 CRUD、验证、设计 |
| ETL 运行 | `/api/v1/etl-runs/` | 运行触发、详情、画布状态 |
| 分析看板 | `/api/v1/dashboards/` | 仪表板管理 |
| Widget | `/api/v1/widgets/` | 图表组件详情与数据 |
| 工作空间 | `/api/v1/workspaces/` | 协作空间管理 |
| 数据分析 | `/api/v1/data/` | 数据查询、导出 |
| 血缘分析 | `/api/v1/analysis/` | 字段血缘、性能分析 |
| 系统监控 | `/api/v1/monitoring/` | 健康检查、系统指标 |
| 调度 | `/api/v1/schedules/` | Cron 定时任务 |
| 通知 | `/api/v1/notifications/` | 告警通知配置 |
| 部门隔离 | `/api/v1/department-isolation-policies/` | 数据隔离策略 |
| 资源访问 | `/api/v1/resource-access-rules/` | 访问规则控制 |
| 公告 | `/api/v1/announcements/` | 公告发布、已读回执 |
| 审计 | `/api/v1/audit-logs/` | 操作日志查询 |
| 健康 | `/health/` | 系统健康检查 |
| 指标 | `/metrics/` | Prometheus 指标 |

> **在线文档**：开发环境访问 [Swagger UI](http://localhost:8000/api/docs/swagger/) · [ReDoc](http://localhost:8000/api/docs/redoc/)。生产环境默认关闭（`ENABLE_API_DOCS=False`）。

---

## 权限体系 (RBAC)

| 角色 | 说明 |
|------|------|
| **admin** | 超级管理员，可访问所有模块和操作 |
| **developer** | 开发人员，可创建/编辑，不可删除生产资源 |
| **viewer** | 观察员，只读访问，可发表评论 |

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

---

## 环境变量

```bash
cp .env.example .env
```

| 变量 | 说明 | 示例 |
|------|------|------|
| `DJANGO_SETTINGS_MODULE` | 配置模块 | `config.settings.production` |
| `SECRET_KEY` | Django 密钥（必填） | `secrets.token_urlsafe(50)` |
| `DEBUG` | 调试模式 | `False`（生产） |
| `ALLOWED_HOSTS` | 允许域名（逗号分隔） | `localhost,example.com` |
| `POSTGRES_HOST` | 数据库主机 | `db`（Docker）或 `localhost` |
| `POSTGRES_DB` | 数据库名 | `datamanagement` |
| `POSTGRES_USER` | 数据库用户 | `dmpuser` |
| `POSTGRES_PASSWORD` | 数据库密码 | 强随机密码 |
| `REDIS_HOST` | Redis 主机 | `redis`（Docker）或 `localhost` |
| `CORS_ALLOWED_ORIGINS` | 跨域白名单 | `http://your-ip` |
| `CSRF_TRUSTED_ORIGINS` | CSRF 信任源 | `http://your-ip` |
| `ENABLE_API_DOCS` | 开放 API 文档 | `False`（生产默认） |
| `SECURE_SSL_REDIRECT` | HTTPS 强制跳转 | `False`（HTTP） / `True`（HTTPS） |
| `NGINX_PORT` | 对外端口 | `80` |

---

## 测试

```bash
# 后端
cd backend
python manage.py test

# 前端
cd frontend
npm run test
npm run lint
```

---

## 常用命令

```bash
# 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建管理员
python manage.py createsuperuser

# 生产启动
gunicorn config.wsgi:application -w 4 -b 0.0.0.0:8000

# Celery
celery -A config worker -l info -P gevent
celery -A config beat -l info

# Docker
docker compose -f docker-compose.production.yml ps
docker compose -f docker-compose.production.yml logs -f backend
docker compose -f docker-compose.production.yml restart
docker compose -f docker-compose.production.yml down
```

---

## 安全

| 措施 | 状态 |
|------|:----:|
| JWT Token 轮转与黑名单 | ✅ |
| 未认证请求默认拒绝（401） | ✅ |
| DRF 全局 `IsAuthenticated` | ✅ |
| CORS 白名单模式 | ✅ |
| XSS / Clickjacking / MIME Sniffing 防护头 | ✅ |
| 审计日志全链路 trace_id | ✅ |
| API 文档生产环境默认关闭 | ✅ |
| 无默认管理员密码 | ✅ |
| `.env` 不入 Git | ✅ |

---

## License

MIT License — 详见 [LICENSE](LICENSE) 文件。
