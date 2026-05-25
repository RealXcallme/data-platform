# Cloud Deployment Guide

## 1. Server Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| OS | Ubuntu 22.04 LTS | Ubuntu 24.04 LTS |
| CPU | 2 cores | 4 cores |
| RAM | 4 GB | 8 GB |
| Disk | 20 GB SSD | 50 GB SSD |
| Network | 1 Mbps | 10 Mbps |

## 2. Install Docker & Git

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com | sudo bash
sudo usermod -aG docker $USER
newgrp docker

# Install Docker Compose
sudo apt install docker-compose-plugin -y

# Install Git
sudo apt install git -y

# Verify
docker --version        # >= 24.x
docker compose version   # >= 2.x
```

## 3. Clone & Setup

```bash
git clone https://github.com/your-org/data-platform.git /opt/data-platform
cd /opt/data-platform
```

## 4. Configure Environment

```bash
# Copy example
cp .env.example .env.production

# Edit with your values
nano .env.production
```

Required variables:
```ini
DJANGO_SETTINGS_MODULE=config.settings.production
SECRET_KEY=<generate-a-random-64-char-string>
ALLOWED_HOSTS=your-server-ip,your-domain.com
CORS_ALLOWED_ORIGINS=http://your-server-ip,https://your-domain.com
POSTGRES_DB=datamanagement
POSTGRES_USER=dmpuser
POSTGRES_PASSWORD=<generate-a-strong-password>
POSTGRES_HOST=db
POSTGRES_PORT=5432
REDIS_HOST=redis
REDIS_PORT=6379
```

Generate SECRET_KEY:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
```

## 5. Start Services

```bash
docker compose -f docker-compose.production.yml up --build -d
```

Check status:
```bash
docker compose -f docker-compose.production.yml ps
```

Expected output: 5 services running (nginx, frontend, backend, db, redis).

## 6. Database Migration

Migration runs automatically in the backend container's startup command:
```yaml
command: >
  sh -c "python manage.py migrate &&
         python create_admin.py &&
         gunicorn ..."
```

Manual migration (if needed):
```bash
docker compose -f docker-compose.production.yml exec backend python manage.py migrate
```

## 7. Create Admin User

Auto-created by `create_admin.py` at startup:
- Username: `admin`
- Password: `admin123`

Change password after first login:
```bash
docker compose -f docker-compose.production.yml exec backend python manage.py changepassword admin
```

Or create new superuser:
```bash
docker compose -f docker-compose.production.yml exec backend python manage.py createsuperuser
```

## 8. Verify Deployment

```bash
# Health check
curl http://localhost/health/
# → {"status":"ok","version":"1.0.0","services":{"db":"ok","redis":"ok"}}

# Swagger
curl http://localhost/api/docs/swagger/

# Login
curl -X POST http://localhost/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Dashboard (browser)
http://your-server-ip/
```

## 9. View Logs

```bash
# All services
docker compose -f docker-compose.production.yml logs -f

# Specific service
docker compose -f docker-compose.production.yml logs -f backend
docker compose -f docker-compose.production.yml logs -f nginx

# Backend app logs (inside container)
docker compose -f docker-compose.production.yml exec backend tail -100 logs/app.log
docker compose -f docker-compose.production.yml exec backend tail -100 logs/errors.log

# Last 100 lines
docker compose -f docker-compose.production.yml logs --tail=100 backend
```

## 10. Common Issues

### Port 80 already in use
```bash
sudo lsof -i :80
sudo systemctl stop nginx   # if system nginx is running
sudo systemctl stop apache2 # if Apache is running
```

### Backend can't connect to Postgres
```bash
docker compose -f docker-compose.production.yml logs db
# Check: "database system is ready to accept connections"
# If not: wait for healthcheck to pass, then restart backend
docker compose -f docker-compose.production.yml restart backend
```

### Migration fails
```bash
# Reset and re-migrate
docker compose -f docker-compose.production.yml exec backend python manage.py migrate --fake-initial
```

### Static files not loading
```bash
docker compose -f docker-compose.production.yml exec backend python manage.py collectstatic --noinput
docker compose -f docker-compose.production.yml restart frontend
```

### Container keeps restarting
```bash
docker compose -f docker-compose.production.yml logs --tail=50 backend
# Common causes:
# - SECRET_KEY not set in production → add to .env.production
# - Database connection refused → check POSTGRES_HOST=db
# - Missing migration → run migrate manually
```

### Disk full
```bash
df -h
docker system prune -a -f   # Clean unused images/containers
```

## 11. Domain & HTTPS (Future)

### Bind Domain

1. Point DNS A record to server IP:
```
your-domain.com → <server-ip>
```

2. Update `.env.production`:
```ini
ALLOWED_HOSTS=your-domain.com
CORS_ALLOWED_ORIGINS=https://your-domain.com
```

3. Restart:
```bash
docker compose -f docker-compose.production.yml up -d
```

### HTTPS with Let's Encrypt

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo certbot renew --dry-run
```

Update `nginx/nginx.conf` to support SSL:
```nginx
server {
    listen 443 ssl;
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    # ... rest of config
}

server {
    listen 80;
    return 301 https://$host$request_uri;
}
```

### Monitoring Stack (Optional)

```bash
docker compose -f docker-compose.production.yml -f docker-compose.monitoring.yml up -d
# Grafana: http://your-server-ip:3000
# Prometheus: http://your-server-ip:9090
```

## Quick Reference

```bash
# Start
docker compose -f docker-compose.production.yml up -d

# Stop
docker compose -f docker-compose.production.yml down

# Restart
docker compose -f docker-compose.production.yml restart

# Rebuild after code changes
docker compose -f docker-compose.production.yml up --build -d

# View running containers
docker compose -f docker-compose.production.yml ps

# Check health
curl http://localhost/health/
```
