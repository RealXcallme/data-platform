#!/bin/sh
set -e

# 仅 web/backend 容器需要执行 migrate / collectstatic / create_admin。
# celery_worker / celery_beat 共享同一个镜像，靠环境变量 RUN_DJANGO_INIT 跳过初始化。
if [ "${RUN_DJANGO_INIT:-true}" = "true" ]; then
    echo "[entrypoint] Running database migrations..."
    python manage.py migrate --noinput

    echo "[entrypoint] Running collectstatic..."
    python manage.py collectstatic --noinput

    echo "[entrypoint] Checking admin user..."
    python create_admin.py || true
else
    echo "[entrypoint] RUN_DJANGO_INIT=false, skipping migrate/collectstatic/admin."
fi

echo "[entrypoint] exec: $@"
exec "$@"
