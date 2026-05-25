"""启动时自动创建默认管理员用户"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from django.contrib.auth.models import User

user, created = User.objects.get_or_create(
    username='admin',
    defaults={
        'email': 'admin@bigdata.com',
        'is_superuser': True,
        'is_staff': True
    }
)
if created:
    user.set_password('admin123')
    user.save()
    print('[init] Admin user created: admin / admin123')
else:
    print('[init] Admin user already exists')
