# PostgreSQL 配置指南

## 1. 本地启动 PostgreSQL

### Docker 方式（推荐）
```bash
cd data-platform
docker compose up -d db redis
```

### 本地安装方式
- 安装 PostgreSQL 14+
- 创建数据库: `CREATE DATABASE datamanagement;`
- 创建用户: `CREATE USER dmpuser WITH PASSWORD 'dmppassword';`
- 授权: `GRANT ALL PRIVILEGES ON DATABASE datamanagement TO dmpuser;`

## 2. 配置环境变量

```bash
cp backend/.env.example backend/.env
# 编辑 backend/.env，确保以下配置正确:
#   DATABASE_TYPE=postgres
#   POSTGRES_HOST=localhost    # Docker 环境用 db
#   POSTGRES_PORT=5432
```

## 3. 数据库迁移

```bash
# 本地运行
cd backend
python manage.py migrate

# Docker 运行
cd data-platform
docker compose exec backend python manage.py migrate
```

## 4. 创建超级用户

```bash
cd backend
python manage.py createsuperuser
```

## 5. pgAdmin 连接

| 参数 | 值 |
|---|---|
| Host | localhost (或 Docker 内网 IP) |
| Port | 5432 |
| Database | datamanagement |
| Username | dmpuser |
| Password | dmppassword |

## 6. 备份与恢复

### 备份
```bash
# Docker
docker compose exec db pg_dump -U dmpuser datamanagement > backup.sql

# 本地
pg_dump -U dmpuser -h localhost datamanagement > backup.sql
```

### 恢复
```bash
# Docker
docker compose exec -T db psql -U dmpuser datamanagement < backup.sql

# 本地
psql -U dmpuser -h localhost datamanagement < backup.sql
```

## 7. 健康检查

```bash
# 检查数据库状态
python manage.py dbshell -- -c "SELECT 1;"

# 或使用 curl
curl http://localhost:8000/health/
```
