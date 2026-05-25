# Data Management Platform - 快速入门指南

**版本**: v2.1  
**更新日期**: 2026-05-25

---

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆项目
cd DataManagementPlatform

# 复制环境配置
cp .env.example .env
```

### 2. 配置数据库

编辑 `.env` 文件：

```env
# 开发环境 (SQLite)
DATABASE_TYPE=sqlite
DEBUG=True

# 或生产环境 (PostgreSQL)
DATABASE_TYPE=postgres
DEBUG=False
POSTGRES_DB=datamanagement
POSTGRES_USER=dmpuser
POSTGRES_PASSWORD=dmppassword
```

### 3. 安装依赖并启动

```bash
# 安装Python依赖
cd backend
pip install -r requirements.txt

# 运行数据库迁移
python manage.py migrate

# 创建管理员账户
python manage.py createsuperuser

# 启动开发服务器
python manage.py runserver
```

---

## 🔐 使用用户认证系统

### 用户注册

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "newuser",
    "password": "password123",
    "email": "newuser@example.com",
    "display_name": "新用户"
  }'
```

**响应**:
```json
{
  "code": 201,
  "message": "User registered successfully",
  "data": {
    "user_id": 2,
    "username": "newuser",
    "email": "newuser@example.com",
    "display_name": "新用户",
    "token": "xxx"
  }
}
```

### 用户登录

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "password"
  }'
```

**响应**:
```json
{
  "code": 200,
  "message": "Login successful",
  "data": {
    "user_id": 1,
    "username": "admin",
    "permissions": ["read", "write", "admin"]
  }
}
```

### 获取用户信息

```bash
curl -X GET http://localhost:8000/api/auth/profile \
  -H "Cookie: sessionid=your-session-id"
```

### 修改密码

```bash
curl -X POST http://localhost:8000/api/auth/change-password \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionid=your-session-id" \
  -d '{
    "old_password": "oldpass",
    "new_password": "newpass123",
    "confirm_password": "newpass123"
  }'
```

---

## 📊 API端点快速参考

### 认证API

| 方法 | 端点 | 功能 |
|------|------|------|
| POST | `/api/auth/register` | 用户注册 |
| POST | `/api/auth/login` | 用户登录 |
| POST | `/api/auth/logout` | 用户登出 |
| GET | `/api/auth/profile` | 获取用户信息 |
| PUT | `/api/auth/profile` | 更新用户信息 |
| POST | `/api/auth/change-password` | 修改密码 |

### 业务API

| 模块 | 前缀 | 端点数 |
|------|------|--------|
| 公告管理 | `/api/v1/announcements/` | 4 |
| 审计日志 | `/api/v1/audit/` | 2 |
| 数据模块 | `/api/v1/data/` | 9 |
| 分析模块 | `/api/v1/analysis/` | 6 |
| 监控模块 | `/api/v1/monitoring/` | 7 |
| 安全模块 | `/api/v1/security/` | 6 |
| 通知模块 | `/api/v1/notification/` | 4 |
| 调度模块 | `/api/v1/schedule/` | 3 |

---

## 🔧 配置说明

### 数据库切换

```env
# SQLite (开发环境)
DATABASE_TYPE=sqlite

# PostgreSQL (生产环境)
DATABASE_TYPE=postgres
```

### 缓存配置

```env
# 本地内存缓存 (开发)
CACHE_TYPE=locmem

# Redis缓存 (生产)
CACHE_TYPE=redis
REDIS_URL=redis://localhost:6379/0
```

---

## 📁 项目结构

```
DataManagementPlatform/
├── backend/
│   ├── auth_api/        # 认证模块 (新增)
│   ├── announcements/   # 公告管理
│   ├── audit/         # 审计日志
│   ├── collaboration/ # 协作模块
│   ├── config/        # Django配置
│   ├── data/          # 数据模块
│   ├── analysis/      # 分析模块
│   ├── monitoring/    # 监控模块
│   ├── security/      # 安全模块
│   ├── notification/  # 通知模块
│   ├── schedule/      # 调度模块
│   └── main/          # 其他模块
├── frontend/          # Vue.js前端
├── nginx/            # Nginx配置
├── docker-compose.yml
└── .env              # 环境配置
```

---

## 🐳 Docker部署

```bash
# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 进入后端容器
docker-compose exec backend bash
```

---

## ✅ 验证清单

- [ ] Django检查通过: `python manage.py check`
- [ ] 数据库迁移完成: `python manage.py migrate`
- [ ] 管理员账户已创建
- [ ] 环境变量已配置
- [ ] 服务已启动

---

## 📚 相关文档

- [OPTIMIZATION_SUMMARY.md](docs/OPTIMIZATION_SUMMARY.md) - 系统优化总结
- [PROJECT_DEPLOYMENT_DOCUMENTATION.md](docs/PROJECT_DEPLOYMENT_DOCUMENTATION.md) - 完整部署文档
- [DATABASE_MIGRATION_SUMMARY.md](docs/DATABASE_MIGRATION_SUMMARY.md) - 数据库迁移总结

---

## 🆘 常见问题

### Q1: 如何切换数据库？

编辑 `.env` 文件中的 `DATABASE_TYPE` 参数。

### Q2: 如何创建管理员？

```bash
python manage.py createsuperuser
```

### Q3: 如何查看所有API端点？

```bash
python manage.py show_urls
```

### Q4: 数据库连接失败？

检查PostgreSQL服务是否运行，以及 `.env` 中的数据库配置是否正确。

---

**快速入门完成！** 项目已准备就绪，可以开始开发了。
