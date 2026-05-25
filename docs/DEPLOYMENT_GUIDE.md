# Data Management Platform - 部署指南

## 📋 文档信息

**项目**: Data Management Platform
**版本**: 2.0
**创建日期**: 2026-05-24
**更新日期**: 2026-07-01
**状态**: ✅ 可用于生产环境

---

## 1. 系统要求

### 1.1 硬件要求

- **CPU**: 至少2核心（推荐4核心）
- **内存**: 至少4GB RAM（推荐8GB）
- **磁盘空间**: 至少20GB可用空间

### 1.2 软件要求

- **操作系统**: Ubuntu 20.04+ / CentOS 8+ / Windows Server 2019+
- **Docker**: 20.10+
- **Docker Compose**: 1.29+
- **Git**: 2.0+

---

## 2. 技术栈

| 组件 | 版本 | 说明 |
|------|------|------|
| Python | 3.11 | 后端开发语言 |
| Django | 6.0 | 后端框架 |
| PostgreSQL | 14 | 主数据库 |
| Redis | 6.2 | 缓存系统 |
| Vue.js | 3.x | 前端框架 |
| Nginx | 1.18 | Web服务器 |
| Docker | 20.10+ | 容器化平台 |
| Docker Compose | 1.29+ | 容器编排 |

---

## 3. 快速部署

### 3.1 方式一：Docker Compose部署（推荐）

```bash
# 1. 克隆项目
git clone <repository-url>
cd DataManagementPlatform

# 2. 复制环境配置文件
cp .env.example .env

# 3. 编辑环境配置文件
nano .env
# 设置SECRET_KEY和其他必要的环境变量

# 4. 启动所有服务
docker-compose up -d

# 5. 检查服务状态
docker-compose ps

# 6. 查看日志
docker-compose logs -f

# 7. 初始化数据库
docker-compose exec backend python manage.py migrate

# 8. 创建管理员账户
docker-compose exec backend python manage.py createsuperuser

# 9. 收集静态文件
docker-compose exec backend python manage.py collectstatic --noinput
```

### 3.2 方式二：手动部署

#### 3.2.1 安装依赖

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3-pip
sudo apt install -y postgresql-14 redis-server nginx

# CentOS/RHEL
sudo yum install -y python311 python311-pip
sudo yum install -y postgresql14 redis nginx
```

#### 3.2.2 配置数据库

```bash
# 启动PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# 创建数据库和用户
sudo -u postgres psql

CREATE DATABASE datamanagement;
CREATE USER dmpuser WITH PASSWORD 'dmppassword';
GRANT ALL PRIVILEGES ON DATABASE datamanagement TO dmpuser;
\q
```

#### 3.2.3 配置Redis

```bash
# 启动Redis
sudo systemctl start redis
sudo systemctl enable redis
```

#### 3.2.4 配置后端

```bash
cd backend

# 创建虚拟环境
python3.11 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
nano .env

# 运行数据库迁移
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser

# 收集静态文件
python manage.py collectstatic --noinput

# 启动开发服务器测试
python manage.py runserver 0.0.0.0:8000
```

#### 3.2.5 配置前端

```bash
cd frontend

# 安装依赖
npm install

# 配置环境变量
cp .env.example .env
nano .env

# 构建生产版本
npm run build
```

#### 3.2.6 配置Nginx

```bash
# 复制Nginx配置
sudo cp nginx/nginx.conf /etc/nginx/nginx.conf

# 测试配置
sudo nginx -t

# 重启Nginx
sudo systemctl restart nginx
sudo systemctl enable nginx
```

---

## 4. 环境配置

### 4.1 环境变量说明

```bash
# Django设置
SECRET_KEY=your-secret-key-here-change-in-production
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,your-domain.com

# 数据库设置
DATABASE_URL=postgres://dmpuser:dmppassword@localhost:5432/datamanagement
POSTGRES_DB=datamanagement
POSTGRES_USER=dmpuser
POSTGRES_PASSWORD=dmppassword
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# Redis设置
REDIS_URL=redis://localhost:6379/0
REDIS_HOST=localhost
REDIS_PORT=6379

# CORS设置
CORS_ALLOWED_ORIGINS=http://localhost:8080,http://localhost:8081,https://your-domain.com
```

### 4.2 生产环境安全建议

1. **SECRET_KEY**: 使用强随机密钥，不要使用默认值
2. **DEBUG**: 生产环境必须设置为False
3. **ALLOWED_HOSTS**: 只添加必要的域名
4. **数据库密码**: 使用强密码，定期更换
5. **CORS**: 生产环境指定具体域名，不要使用通配符

---

## 5. SSL/TLS配置

### 5.1 使用Let's Encrypt（推荐）

```bash
# 安装Certbot
sudo apt install -y certbot python3-certbot-nginx

# 获取SSL证书
sudo certbot --nginx -d your-domain.com

# 自动续期测试
sudo certbot renew --dry-run
```

### 5.2 自签名证书（仅用于测试）

```bash
# 生成私钥
openssl genrsa -out nginx/ssl/key.pem 2048

# 生成证书
openssl req -new -x509 -key nginx/ssl/key.pem -out nginx/ssl/cert.pem -days 365

# 设置权限
chmod 600 nginx/ssl/key.pem
```

---

## 6. 运维管理

### 6.1 启动和停止服务

```bash
# 启动所有服务
docker-compose up -d

# 停止所有服务
docker-compose down

# 停止并删除数据卷
docker-compose down -v

# 重启特定服务
docker-compose restart backend
```

### 6.2 查看日志

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend

# 查看最近N行日志
docker-compose logs --tail=100 backend
```

### 6.3 数据库备份

```bash
# 备份数据库
docker-compose exec -T db pg_dump -U dmpuser datamanagement > backup_$(date +%Y%m%d_%H%M%S).sql

# 恢复数据库
cat backup_file.sql | docker-compose exec -T db psql -U dmpuser datamanagement
```

### 6.4 清理Docker资源

```bash
# 删除未使用的镜像
docker image prune -a

# 删除未使用的卷
docker volume prune

# 删除未使用的网络
docker network prune

# 清理所有未使用的资源
docker system prune -a
```

---

## 7. 监控和日志

### 7.1 健康检查端点

- **Nginx**: http://your-domain.com/health
- **Backend**: http://your-domain.com/api/v1/monitoring/system/heartbeat

### 7.2 日志位置

```bash
# Docker Compose日志
docker-compose logs -f

# Nginx日志
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log

# Django应用日志
docker-compose logs backend
```

### 7.3 监控工具建议

- **Prometheus**: 指标收集
- **Grafana**: 可视化监控
- **ELK Stack**: 日志分析
- **Sentry**: 错误追踪

---

## 8. 性能优化

### 8.1 PostgreSQL优化

```sql
-- 启用查询统计
ALTER SYSTEM SET shared_preload_libraries = 'pg_stat_statements';

-- 连接池配置
ALTER SYSTEM SET max_connections = 200;

-- 内存配置
ALTER SYSTEM SET effective_cache_size = '4GB';
ALTER SYSTEM SET work_mem = '64MB';
ALTER SYSTEM SET maintenance_work_mem = '256MB';

-- 重启PostgreSQL使配置生效
SELECT pg_reload_conf();
```

### 8.2 Redis优化

```bash
# Redis配置
maxmemory 2gb
maxmemory-policy allkeys-lru
appendonly yes
```

### 8.3 Nginx优化

```nginx
# worker进程数
worker_processes auto;

# worker连接数
worker_connections 2048;

# 启用gzip压缩
gzip on;
gzip_types text/plain text/css application/json application/javascript;

# 静态文件缓存
location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

### 8.4 Django优化

```python
# settings.py
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}

# 数据库连接池
CONN_MAX_AGE = 600
```

---

## 9. 故障排除

### 9.1 常见问题

#### 问题1: Docker容器无法启动

```bash
# 检查容器状态
docker-compose ps

# 查看详细日志
docker-compose logs backend

# 常见原因：
# - 端口被占用
# - 环境变量未设置
# - 数据库连接失败
```

#### 问题2: 数据库迁移失败

```bash
# 检查数据库连接
docker-compose exec db psql -U dmpuser -d datamanagement -c "SELECT 1;"

# 手动运行迁移
docker-compose exec backend python manage.py migrate

# 检查迁移状态
docker-compose exec backend python manage.py showmigrations
```

#### 问题3: 前端无法访问后端API

```bash
# 检查后端是否运行
curl http://localhost:8000/api/v1/monitoring/system/heartbeat

# 检查Nginx配置
nginx -t

# 检查代理配置
docker-compose logs nginx
```

#### 问题4: SSL证书问题

```bash
# 检查证书有效期
openssl x509 -in nginx/ssl/cert.pem -noout -dates

# 续期证书
certbot renew

# 重新加载Nginx配置
nginx -s reload
```

### 9.2 日志分析

```bash
# 分析访问日志
awk '{print $1}' /var/log/nginx/access.log | sort | uniq -c | sort -rn | head -20

# 分析错误日志
grep -i error /var/log/nginx/error.log | tail -20

# 分析Django错误
docker-compose logs backend | grep ERROR
```

---

## 10. 安全性加固

### 10.1 防火墙配置

```bash
# Ubuntu/Debian (UFW)
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# CentOS/RHEL (firewalld)
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

### 10.2 Fail2Ban配置

```bash
# 安装Fail2Ban
sudo apt install -y fail2ban

# 配置
sudo cp /etc/fail2ban/jail.conf /etc/fail2ban/jail.local
sudo nano /etc/fail2ban/jail.local

# 启动服务
sudo systemctl start fail2ban
sudo systemctl enable fail2ban
```

### 10.3 定期安全更新

```bash
# Ubuntu/Debian
sudo apt update && sudo apt upgrade -y

# CentOS/RHEL
sudo yum update -y
```

---

## 11. 扩展部署

### 11.1 负载均衡

```yaml
# docker-compose.prod.yml
services:
  backend:
    deploy:
      replicas: 3
    restart: always

  nginx:
    image: nginx:1.18-alpine
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - backend
```

### 11.2 高可用数据库

```yaml
# PostgreSQL主从复制配置
services:
  db_master:
    image: postgres:14
    environment:
      POSTGRES_REPLICATION: master
    volumes:
      - pg_master_data:/var/lib/postgresql/data

  db_slave:
    image: postgres:14
    environment:
      POSTGRES_REPLICATION: slave
      POSTGRES_MASTER_HOST: db_master
    depends_on:
      - db_master
```

---

## 12. 备份策略

### 12.1 自动备份脚本

```bash
#!/bin/bash
# backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=/backups
DB_NAME=datamanagement
DB_USER=dmpuser

# 创建备份目录
mkdir -p $BACKUP_DIR

# 备份数据库
docker-compose exec -T db pg_dump -U $DB_USER $DB_NAME > $BACKUP_DIR/db_$DATE.sql

# 备份上传文件
tar -czf $BACKUP_DIR/uploads_$DATE.tar.gz uploads/

# 删除7天前的备份
find $BACKUP_DIR -type f -mtime +7 -delete

# 上传到远程存储（可选）
# aws s3 cp $BACKUP_DIR/db_$DATE.sql s3://your-bucket/backups/

echo "Backup completed: $DATE"
```

### 12.2 Crontab配置

```bash
# 每天凌晨2点执行备份
0 2 * * * /path/to/backup.sh >> /var/log/backup.log 2>&1
```

---

## 13. 更新和升级

### 13.1 应用更新

```bash
# 拉取最新代码
git pull origin main

# 重新构建镜像
docker-compose build backend
docker-compose build frontend

# 重启服务
docker-compose up -d

# 运行数据库迁移
docker-compose exec backend python manage.py migrate

# 收集静态文件
docker-compose exec backend python manage.py collectstatic --noinput
```

### 13.2 版本升级

```bash
# 备份当前版本
docker-compose down
cp -r backend backend_backup_$(date +%Y%m%d)

# 升级依赖
cd backend
pip install -U -r requirements.txt

# 测试新版本
python manage.py check
python manage.py test

# 重新部署
docker-compose up -d
```

---

## 14. 联系和支持

如遇到问题，请参考：

- [API完整文档](docs/API_COMPLETE_DOCUMENTATION.md)
- [测试运行指南](docs/TEST_RUNNING_GUIDE.md)
- [Django文档](https://docs.djangoproject.com/)
- [Vue.js文档](https://vuejs.org/)
- [Docker文档](https://docs.docker.com/)
- [Nginx文档](http://nginx.org/en/docs/)

---

**部署指南版本**: 2.0
**最后更新**: 2026-07-01
**维护人**: Development Team
