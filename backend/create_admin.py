"""启动时自动创建默认管理员用户"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

import django
django.setup()

from django.contrib.auth.models import User

DJANGO_SETTINGS = os.environ.get('DJANGO_SETTINGS_MODULE', 'config.settings.development')
admin_user = os.environ.get('ADMIN_USER', 'admin')
admin_password = os.environ.get('ADMIN_PASSWORD', 'admin123')
admin_email = os.environ.get('ADMIN_EMAIL', 'admin@bigdata.com')

user, created = User.objects.get_or_create(
    username=admin_user,
    defaults={
        'email': admin_email,
        'is_superuser': True,
        'is_staff': True
    }
)
if created:
    user.set_password(admin_password)
    user.save()
    print(f'[init] Admin user created: {admin_user} / {admin_password}')
else:
    user.set_password(admin_password)
    user.save()
    print(f'[init] Admin user already exists, password updated')
