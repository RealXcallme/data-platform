# Data Management Platform 项目部署文档

**文档版本**: v2.0  
**最后更新**: 2026-05-25  
**维护团队**: Development Team

---

## 目录

1. [项目概述](#1-项目概述)
2. [技术架构](#2-技术架构)
3. [系统要求](#3-系统要求)
4. [部署前准备](#4-部署前准备)
5. [快速部署](#5-快速部署)
6. [手动部署](#6-手动部署)
7. [模块详解](#7-模块详解)
8. [配置说明](#8-配置说明)
9. [验证和测试](#9-验证和测试)
10. [监控和维护](#10-监控和维护)
11. [常见问题](#11-常见问题)

---

## 1. 项目概述

### 1.1 项目简介

Data Management Platform (DMP) 是一个功能完整的数据管理平台，提供数据导入导出、数据血缘分析、系统监控、安全管理、通知系统等功能。

### 1.2 核心功能模块

| 模块名称 | 功能描述 | API端点前缀 |
|---------|---------|------------|
| 公告管理 | 系统公告发布和管理 | `/api/v1/announcements` |
| 审计日志 | 操作审计和日志查询 | `/api/v1/audit` |
| 执行任务 | 任务执行和管理 | `/api/v1/execution` |
| 工作流编排 | 工作流设计和调度 | `/api/v1/orchestration` |
| 权限管理 | 用户权限和角色管理 | `/api/v1/permissions` |
| 协作模块 | 协作、分享功能 | `/api` |
| 数据模块 | 数据导入导出、版本管理 | `/api/v1/data` |
| 分析模块 | 数据血缘、性能分析 | `/api/v1/analysis` |
| 监控模块 | 系统健康监控、同步监控 | `/api/v1/monitoring` |
| 安全模块 | 组织结构、权限审批 | `/api/v1/security` |
| 通知模块 | 钉钉、微信、邮件通知 | `/api/v1/notification` |
| 调度模块 | 任务调度、重试 | `/api/v1/schedule` |
| 其他模块 | 执行任务、维度层级 | `/api` |

### 1.3 项目结构

```
DataManagementPlatform/
├── backend/              # Django 后端服务
│   ├── config/         # Django 项目配置
│   ├── announcements/  # 公告管理模块
│   ├── audit/        # 审计日志模块
│   ├── collaboration/ # 协作模块
│   ├── data/          # 数据模块
│   ├── analysis/      # 分析模块
│   ├── monitoring/   # 监控模块
│   ├── security/     # 安全模块
│   ├── notification/ # 通知模块
│   ├── schedule/    # 调度模块
│   ├── main/        # 其他模块
│   └── ...        # 其他模块
├── frontend/         # Vue.js 前端应用
│   ├── src/
│   │   ├── components/
│   │   ├── views/
│   │   ├── services/
│   │   └── ...
│   └── public/
├── nginx/            # Nginx 配置
├── docs/             # 项目文档
├── docker-compose.yml
└── .env.example
└── README.md
```

---

## 2. 技术架构

### 2.1 技术栈

| 层级 | 技术选型 | 版本 | 说明 |
|------|---------|------|------|
| **前端框架** | Vue.js | 3.4.x | 渐进式JavaScript框架 |
| **后端框架** | Django | 4.2.x | Python Web框架 |
| **API框架** | Django REST Framework | - | RESTful API开发 |
| **数据库** | PostgreSQL | 14.x | 关系型数据库 |
| **缓存系统** | Redis | 6.2 | 键值存储、缓存 |
| **Web服务器** | Nginx | 1.18 | 反向代理、负载均衡 |
| **容器技术** | Docker | 20.10+ | 应用容器化 |
| **容器编排** | Docker Compose | 1.29+ | 多容器编排 |
| **前端构建** | Vue CLI | 5.0.x | 前端构建工具 |
| **后端WSGI** | Gunicorn | - | WSGI服务器 |

### 2.2 架构图

```
                    ┌──────────────────┐
                    │   前端应用   │ (Vue.js)
                    │  (8082)   │
                    └──────┬───────┘
                           │
                           │ HTTP
                           ▼
                    ┌──────────────┐
                    │   Nginx     │ (80/443
                    └──────┬───────┘
                           │
            ┌──────────────┼──────────────┐
            │              │              │
            ▼              ▼              ▼
    ┌───────────┐   ┌───────────┐   ┌───────────┐
    │  后端服务  │   │ PostgreSQL│   │   Redis   │
    │ (8000)  │   │  (5432)  │   │  (6379)  │
    └───────────┘   └───────────┘   └───────────┘
```

---

## 3. 系统要求

### 3.1 硬件要求

| 配置级别 | CPU | 内存 | 磁盘空间 | 推荐用途 |
|---------|-----|--------|---------|
| **开发环境** | 2核+ | 4GB+ | 20GB+ | 开发和测试 |
| **测试环境** | 4核+ | 8GB+ | 50GB+ | 功能测试和集成测试 |
| **生产环境** | 8核+ | 16GB+ | 100GB+ | 生产环境部署 |

### 3.2 软件要求

#### 操作系统支持
- **Linux**: Ubuntu 20.04+, CentOS 8+, Debian 11+ (推荐)
- **Windows**: Windows 10/11, Windows Server 2019+
- **macOS**: macOS 11+

#### 软件依赖
- **Docker**: 20.10.0 或更高版本
- **Docker Compose**: 1.29.0 或更高版本
- **Python**: 3.11+ (仅用于手动部署)
- **Node.js**: 18+ (仅用于手动部署)
- **npm**: 9+ (仅用于手动部署)
- **Git**: 2.0+ (用于版本管理)

### 3.3 网络要求

| 端口 | 用途 | 是否必须开放 |
|------|------|------------|
| 80 | HTTP访问 | 是 |
| 443 | HTTPS访问 | 是（生产环境） |
| 5432 | PostgreSQL数据库 | 内部 |
| 6379 | Redis缓存 | 内部 |
| 8000 | Django后端（开发环境） | 可选 |
| 8082 | Vue前端（开发环境） | 可选 |

---

## 4. 部署前准备

### 4.1 环境准备

#### 4.1.1 Linux 系统更新
```bash
# Ubuntu/Debian
sudo apt update
sudo apt upgrade -y

# CentOS/RHEL
sudo yum update -y
```

#### 4.1.2 Docker 安装
```bash
# 安装 Docker (Ubuntu)
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# 启动并设置开机自启
sudo systemctl start docker
sudo systemctl enable docker

# 验证安装
docker --version
docker-compose --version
```

#### 4.1.3 防火墙配置
```bash
# 开放必要端口
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 4.2 获取项目代码

```bash
# 克隆项目仓库
git clone <repository-url>
cd DataManagementPlatform

# 或从备份恢复
# tar -xzf dmp-backup.tar.gz
```

### 4.3 环境配置

#### 4.3.1 复制环境变量配置
```bash
# 复制示例配置
cp .env.example .env

# 编辑配置文件
nano .env
```

#### 4.3.2 环境变量说明

参见 [8.2 环境变量配置](#82-环境变量配置) 章节进行详细配置。

---

## 5. 快速部署（Docker）

### 5.1 Docker Compose 部署（推荐）

#### 5.1.1 快速启动

```bash
# 1. 进入项目目录
cd DataManagementPlatform

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，设置 SECRET_KEY 等参数

# 3. 构建并启动所有服务
docker-compose up -d

# 4. 查看服务状态
docker-compose ps

# 5. 查看日志
docker-compose logs -f
```

#### 5.1.2 服务启动顺序

Docker Compose 会按照以下顺序自动启动服务：
1. **PostgreSQL 数据库** (健康检查通过后
2. **Redis 缓存** (健康检查通过后
3. **Django 后端应用** (运行数据库迁移)
4. **Vue.js 前端应用**
5. **Nginx 反向代理**

#### 5.1.3 验证部署

```bash
# 检查容器状态
docker-compose ps

# 访问应用
# 前端: http://localhost
# 后端API: http://localhost/api/v1/monitoring/system/heartbeat

# 健康检查
curl http://localhost/api/v1/monitoring/system/heartbeat
```

#### 5.1.4 停止服务

```bash
# 停止所有服务
docker-compose down

# 停止并删除数据卷（慎用！）
docker-compose down -v
```

### 5.2 Docker 命令速查表

| 命令 | 说明 |
|------|------|
| `docker-compose up -d` | 后台启动所有服务 |
| `docker-compose down` | 停止所有服务 |
| `docker-compose ps` | 查看服务状态 |
| `docker-compose logs -f` | 实时查看日志 |
| `docker-compose restart [服务名] | 重启特定服务 |
| `docker-compose exec [服务名] bash` | 进入服务容器 |
| `docker-compose build` | 重新构建镜像 |

---

## 6. 手动部署

### 6.1 后端部署

#### 6.1.1 安装 Python 依赖

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

#### 6.1.2 数据库配置

编辑 [config/settings.py](file:///e:/002project/007programe/002data/backend/config/settings.py)

```python
# 使用 PostgreSQL 配置示例
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'datamanagement',
        'USER': 'dmpuser',
        'PASSWORD': 'yourpassword',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# Redis 缓存配置
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

#### 6.1.3 数据库初始化

```bash
# 运行数据库迁移
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser

# 收集静态文件
python manage.py collectstatic --noinput
```

#### 6.1.4 启动后端服务

```bash
# 开发环境
python manage.py runserver 0.0.0.0:8000

# 生产环境（使用 Gunicorn）
pip install gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

### 6.2 前端部署

#### 6.2.1 安装 Node.js 依赖

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install
```

#### 6.2.2 构建生产版本

```bash
# 构建生产版本
npm run build

# 构建产物在 dist/ 目录
```

#### 6.2.3 启动开发服务器

```bash
# 开发环境启动
npm run dev
```

### 6.3 Nginx 配置

#### 6.3.1 安装 Nginx

```bash
# Ubuntu/Debian
sudo apt install nginx -y

# CentOS/RHEL
sudo yum install nginx -y
```

#### 6.3.2 配置 Nginx

将项目的 [nginx/nginx.conf](file:///e:/002project/007programe/002data/nginx/nginx.conf) 复制到系统配置目录。

```bash
# 复制配置文件
sudo cp nginx/nginx.conf /etc/nginx/nginx.conf

# 测试配置
sudo nginx -t

# 启动 Nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

---

## 7. 模块详解

### 7.1 PostgreSQL 数据库模块

#### 7.1.1 模块功能
- 存储所有业务数据
- 用户数据、配置数据
- 审计日志数据

#### 7.1.2 部署位置
- Docker: `dmp_postgres` 容器
- 端口: 5432
- 数据卷: `postgres_data`

#### 7.1.3 依赖关系
- 无依赖

#### 7.1.4 配置参数
| 参数 | 默认值 | 说明 |
|------|--------|------|
| POSTGRES_DB | datamanagement | 数据库名称 |
| POSTGRES_USER | dmpuser | 数据库用户 |
| POSTGRES_PASSWORD | dmppassword | 数据库密码 |
| POSTGRES_HOST | db | 数据库主机 |

#### 7.1.5 启动方式
```bash
# Docker 方式：自动启动
# 手动方式：systemctl start postgresql
```

#### 7.1.6 验证方法
```bash
# Docker
docker-compose exec db psql -U dmpuser -d datamanagement -c "SELECT 1;"

# 手动
psql -U dmpuser -d datamanagement -c "SELECT 1;"
```

---

### 7.2 Redis 缓存模块

#### 7.2.1 模块功能
- 会话存储
- 缓存热点数据
- 任务队列

#### 7.2.2 部署位置
- Docker: `dmp_redis` 容器
- 端口: 6379
- 数据卷: `redis_data`

#### 7.2.3 依赖关系
- 无依赖

#### 7.2.4 配置参数
| 参数 | 默认值 | 说明 |
|------|--------|------|
| REDIS_HOST | redis | Redis主机 |
| REDIS_PORT | 6379 | Redis端口 |
| REDIS_DB | 0 | Redis数据库 |

#### 7.2.5 启动方式
```bash
# Docker 方式：自动启动
# 手动方式：systemctl start redis
```

#### 7.2.6 验证方法
```bash
# Docker
docker-compose exec redis redis-cli ping

# 手动
redis-cli ping
```

---

### 7.3 Django 后端模块

#### 7.3.1 模块功能
- 提供 RESTful API
- 业务逻辑处理
- 用户认证授权
- 数据验证

#### 7.3.2 部署位置
- Docker: `dmp_backend` 容器
- 端口: 8000
- 代码目录: `./backend

#### 7.3.3 依赖关系
- PostgreSQL 数据库 (必须)
- Redis 缓存 (必须)

#### 7.3.4 配置参数
参见 [8.1 Django 配置](#81-django-配置)

#### 7.3.5 启动方式
```bash
# Docker：自动启动，执行数据库迁移
# 手动：python manage.py runserver 0.0.0.0:8000
```

#### 7.3.6 验证方法
```bash
# 健康检查
curl http://127.0.0.1:8000/api/v1/monitoring/system/heartbeat

# Django 管理后台
# http://127.0.0.1:8000/admin/
```

---

### 7.4 Vue.js 前端模块

#### 7.4.1 模块功能
- 用户交互界面
- 数据可视化
- 前端路由管理

#### 7.4.2 部署位置
- Docker: `dmp_frontend` 容器
- 端口: 8081 (Docker) / 8082 (开发)
- 代码目录: `./frontend`

#### 7.4.3 依赖关系
- Django 后端 API (必须)

#### 7.4.4 配置参数
参见 [8.3 前端配置](#83-前端配置)

#### 7.4.5 启动方式
```bash
# Docker：自动启动
# 开发环境：npm run dev
# 生产环境：nginx 服务 dist/ 目录
```

#### 7.4.6 验证方法
```bash
# 访问前端
# http://localhost:8082
```

---

### 7.5 Nginx 反向代理模块

#### 7.5.1 模块功能
- 反向代理前后端
- 负载均衡
- SSL/TLS 终止
- 静态资源服务

#### 7.5.2 部署位置
- Docker: `dmp_nginx` 容器
- 端口: 80/443
- 配置: [nginx/nginx.conf](file:///e:/002project/007programe/002data/nginx/nginx.conf)

#### 7.5.3 依赖关系
- 前端服务 (必须)
- 后端服务 (必须)

#### 7.5.4 配置参数
参见 [8.4 Nginx 配置](#84-nginx-配置)

#### 7.5.5 启动方式
```bash
# Docker：自动启动
# 手动：systemctl start nginx
```

#### 7.5.6 验证方法
```bash
# 健康检查
curl http://localhost/health

# 查看 Nginx 状态
sudo nginx -t
```

---

## 8. 配置说明

### 8.1 Django 配置

#### 8.1.1 核心配置文件

编辑 [backend/config/settings.py](file:///e:/002project/007programe/002data/backend/config/settings.py)

**关键配置项**：

```python
# SECRET_KEY (生产环境必须修改！
SECRET_KEY = 'your-production-secret-key-here'

# 调试模式
DEBUG = False  # 生产环境必须为 False

# 允许的主机
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'your-domain.com']

# 数据库配置
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('POSTGRES_DB', 'datamanagement'),
        'USER': os.environ.get('POSTGRES_USER', 'dmpuser'),
        'PASSWORD': os.environ.get('POSTGRES_PASSWORD', 'dmppassword'),
        'HOST': os.environ.get('POSTGRES_HOST', 'localhost'),
        'PORT': os.environ.get('POSTGRES_PORT', '5432'),
    }
}

# CORS 配置
CORS_ALLOWED_ORIGINS = [
    "http://localhost:8080",
    "http://localhost:8082",
    "https://your-domain.com",
]
CORS_ALLOW_ALL_ORIGINS = True  # 开发环境

# 时区设置
TIME_ZONE = 'Asia/Shanghai'
```

#### 8.1.2 INSTALLED_APPS

已安装应用列表
```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',
    'rest_framework',
    # 项目应用
    'announcements',
    'audit',
    'execution',
    'orchestration',
    'permissions',
    'collaboration',
    'data',
    'analysis',
    'monitoring',
    'security',
    'notification',
    'schedule',
    'main',
]
```

### 8.2 环境变量配置

#### 8.2.1 .env 文件配置

复制 [.env.example](file:///e:/002project/007programe/002data/.env.example) 为 `.env`：

```env
# Django 设置
SECRET_KEY=your-production-secret-key-here
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,your-domain.com

# PostgreSQL 数据库
DATABASE_URL=postgres://dmpuser:dmppassword@db:5432/datamanagement
POSTGRES_DB=datamanagement
POSTGRES_USER=dmpuser
POSTGRES_PASSWORD=dmppassword
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Redis 缓存
REDIS_URL=redis://redis:6379/0
REDIS_HOST=redis
REDIS_PORT=6379

# CORS 设置
CORS_ALLOWED_ORIGINS=http://localhost:8080,http://localhost:8082,https://your-domain.com
```

#### 8.2.2 生产环境安全配置要点

1. **修改 SECRET_KEY
   ```python
   import secrets
   print(secrets.token_urlsafe(50))
   ```

2. **配置 ALLOWED_HOSTS
   - 只添加需要的域名
   - 不要使用通配符 *

3. **数据库密码
   - 使用强密码
   - 定期更换

4. **DEBUG 模式
   - 生产环境必须设置为 False

### 8.3 前端配置

#### 8.3.1 Vue CLI 配置

编辑 [frontend/vue.config.js](file:///e:/002project/007programe/002data/frontend/vue.config.js)

```javascript
module.exports = {
  devServer: {
    host: '0.0.0.0',
    port: 8082,
    allowedHosts: 'all',
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
        ws: true,
      }
    }
  }
}
```

#### 8.3.2 API 客户端配置

编辑 [frontend/src/utils/api.js](file:///e:/002project/007programe/002data/frontend/src/utils/api.js)

### 8.4 Nginx 配置

#### 8.4.1 nginx.conf 配置说明

关键配置项：

```nginx
# 前端静态资源
location / {
    proxy_pass http://frontend;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}

# 后端 API
location /api/ {
    proxy_pass http://backend;
    proxy_set_header Host $host;
    proxy_connect_timeout 300s;
    proxy_send_timeout 300s;
    proxy_read_timeout 300s;
}

# 健康检查
location /health {
    return 200 'healthy';
    add_header Content-Type text/plain;
}
```

#### 8.4.2 SSL/TLS 配置

```nginx
server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    # ... 其他配置
}
```

---

## 9. 验证和测试

### 9.1 部署验证检查清单

- [ ] 所有 Docker 容器正常运行
- [ ] PostgreSQL 数据库健康检查通过
- [ ] Redis 缓存健康检查通过
- [ ] Django 后端 API 响应正常
- [ ] Vue.js 前端页面正常加载
- [ ] Nginx 反向代理正常
- [ ] 前后端通信正常
- [ ] 数据库迁移成功
- [ ] 静态文件正确收集

### 9.2 健康检查端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | Nginx 健康检查 |
| `/api/v1/monitoring/system/heartbeat` | GET | 系统心跳 |
| `/api/v1/monitoring/health-check/sources` | GET | 数据源健康检查 |

### 9.3 API 测试示例

```bash
# 系统心跳检查
curl http://localhost/api/v1/monitoring/system/heartbeat

# 数据导出测试
curl -X POST http://localhost/api/v1/data/export \
  -H "Content-Type: application/json" \
  -d '{"dataset_id": "ds001", "format": "csv"}'

# 公告列表
curl http://localhost/api/v1/announcements/list
```

### 9.4 前端功能测试

1. 访问 http://localhost:8082
2. 检查页面正常加载
3. 测试导航菜单
4. 测试数据导入导出
5. 测试各个功能模块

---

## 10. 监控和维护

### 10.1 日志管理

#### 10.1.1 查看日志

```bash
# Docker 日志
docker-compose logs -f

# 特定服务日志
docker-compose logs -f backend
docker-compose logs -f nginx

# Nginx 日志
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

#### 10.1.2 日志轮转

配置日志轮转防止磁盘满：

```bash
# /etc/logrotate.d/dmp
/var/log/dmp/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 0640 www-data www-data
}
```

### 10.2 备份策略

#### 10.2.1 数据库备份

```bash
#!/bin/bash
# backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=/backups

# 备份数据库
docker-compose exec -T db pg_dump -U dmpuser datamanagement > $BACKUP_DIR/db_$DATE.sql

# 备份上传文件
tar -czf $BACKUP_DIR/uploads_$DATE.tar.gz backend/media/

# 删除 7 天前的备份
find $BACKUP_DIR -type f -mtime +7 -delete
```

#### 10.2.2 Crontab 定时备份

```bash
# 每天凌晨 2 点备份
0 2 * * * /path/to/backup.sh >> /var/log/dmp-backup.log 2>&1
```

### 10.3 更新和升级

#### 10.3.1 代码更新

```bash
# 拉取最新代码
git pull origin main

# 重新构建并重启
docker-compose build
docker-compose up -d

# 运行数据库迁移
docker-compose exec backend python manage.py migrate
```

#### 10.3.2 版本升级

```bash
# 备份数据
docker-compose down
cp -r backend backend_backup_$(date +%Y%m%d)

# 更新依赖
cd backend
source venv/bin/activate
pip install -U -r requirements.txt

# 测试
python manage.py check
python manage.py test

# 重新部署
docker-compose up -d
```

### 10.4 性能优化

#### 10.4.1 数据库优化

```sql
-- 慢查询日志
ALTER SYSTEM SET log_min_duration_statement = 1000;

-- 连接池
ALTER SYSTEM SET max_connections = 200;
```

#### 10.4.2 缓存策略

```python
# settings.py
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'TIMEOUT': 300,  # 5 分钟
    }
}
```

---

## 11. 常见问题

### 11.1 常见问题解答

#### Q1: Docker 容器启动失败

**A**: 检查端口占用和资源限制

```bash
# 检查端口占用
netstat -tulpn | grep -E '80|443|5432|6379|8000'

# 查看 Docker 日志
docker-compose logs
```

#### Q2: 数据库连接失败

**A**: 检查数据库服务是否正常

```bash
# 检查健康检查
docker-compose ps

# 检查容器日志
docker-compose logs db
```

#### Q3: 前端代理 500 错误

**A**: 检查代理配置

- 确保后端正常运行
- 检查 [vue.config.js](file:///e:/002project/007programe/002data/frontend/vue.config.js) 代理配置

#### Q4: 静态文件 404

**A**: 收集静态文件

```bash
docker-compose exec backend python manage.py collectstatic --noinput
```

#### Q5: 迁移错误

**A**: 检查数据库连接

```bash
docker-compose exec backend python manage.py migrate --fake
docker-compose exec backend python manage.py migrate
```

### 11.2 故障排查流程

1. 检查服务状态
2. 查看相关日志
3. 检查网络连接
4. 验证配置文件
5. 重启相关服务

---

## 附录

### A. 快速参考命令

| 操作 | 命令 |
|------|------|
| 启动所有服务 | `docker-compose up -d` |
| 停止所有服务 | `docker-compose down` |
| 查看服务状态 | `docker-compose ps` |
| 查看日志 | `docker-compose logs -f` |
| 进入容器 | `docker-compose exec [service] bash` |
| 运行迁移 | `docker-compose exec backend python manage.py migrate` |
| 创建超级用户 | `docker-compose exec backend python manage.py createsuperuser` |
| 重启服务 | `docker-compose restart [service]` |

### B. 端口映射

| 服务 | 内部端口 | 外部端口 | 协议 |
|------|----------|--------|------|
| PostgreSQL | 5432 | 5432 | TCP |
| Redis | 6379 | 6379 | TCP |
| Django | 8000 | 8000 | TCP |
| Vue (Dev | 8081 | 8082 | TCP |
| Nginx | 80, 443 | 80, 443 | TCP |

### C. 目录结构参考

```
DataManagementPlatform/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── config/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── announcements/
│   ├── audit/
│   ├── collaboration/
│   ├── data/
│   ├── analysis/
│   ├── monitoring/
│   ├── security/
│   ├── notification/
│   ├── schedule/
│   └── main/
├── frontend/
│   ├── package.json
│   ├── vue.config.js
│   └── src/
├── nginx/
│   └── nginx.conf
├── docker-compose.yml
└── .env
```

### D. 参考文档

- [API 完整文档](API_COMPLETE_DOCUMENTATION.md)
- [部署指南](DEPLOYMENT_GUIDE.md)
- [测试运行指南](TEST_RUNNING_GUIDE.md)
- Django 官方文档: https://docs.djangoproject.com/
- Vue.js 官方文档: https://vuejs.org/
- Docker 官方文档: https://docs.docker.com/
- Nginx 官方文档: http://nginx.org/en/docs/

---

**文档结束**

如有疑问请联系维护团队。
