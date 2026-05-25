"""Production Settings"""
import os
from .base import *

DEBUG = False
SECRET_KEY = os.environ.get('SECRET_KEY')  # Must be set in production
if not SECRET_KEY:
    raise RuntimeError('SECRET_KEY must be set in production environment')

ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost').split(',')
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = os.getenv('CORS_ALLOWED_ORIGINS', '').split(',') if os.getenv('CORS_ALLOWED_ORIGINS') else []

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'True').lower() == 'true'
CSRF_COOKIE_SECURE = os.getenv('CSRF_COOKIE_SECURE', 'True').lower() == 'true'

LOGGING['handlers']['console']['level'] = 'WARNING'
LOGGING['loggers']['api']['level'] = 'INFO'
