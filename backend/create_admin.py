"""启动时条件创建管理员 — 仅当 DJANGO_SUPERUSER_USERNAME 环境变量已设置时执行"""
import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.production')

import django
django.setup()

from django.contrib.auth.models import User

username = os.environ.get('DJANGO_SUPERUSER_USERNAME')
password = os.environ.get('DJANGO_SUPERUSER_PASSWORD')
email = os.environ.get('DJANGO_SUPERUSER_EMAIL', '')

if not username or not password:
    print('[init] DJANGO_SUPERUSER_USERNAME/PASSWORD not set, skipping admin creation.')
    print('[init] To create admin: docker compose -f docker-compose.production.yml exec backend python manage.py createsuperuser')
    sys.exit(0)

user, created = User.objects.get_or_create(
    username=username,
    defaults={
        'email': email,
        'is_superuser': True,
        'is_staff': True,
    }
)
if created:
    user.set_password(password)
    user.save()
    print(f'[init] Admin user "{username}" created.')
else:
    user.set_password(password)
    user.is_superuser = True
    user.is_staff = True
    user.email = email
    user.save()
    print(f'[init] Admin user "{username}" already exists, password updated.')
