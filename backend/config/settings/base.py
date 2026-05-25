"""Django Base Settings — 所有环境共用"""
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Load .env
try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / '.env')
except ImportError:
    pass

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-dev-key-change-in-production')

DEBUG = False
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'django.contrib.admin', 'django.contrib.auth', 'django.contrib.contenttypes',
    'django.contrib.sessions', 'django.contrib.messages', 'django.contrib.staticfiles',
    'corsheaders', 'rest_framework', 'drf_spectacular', 'drf_spectacular_sidecar',
    'rest_framework_simplejwt.token_blacklist', 'django_prometheus',
    'auth_api', 'announcements', 'permissions', 'audit', 'execution', 'orchestration',
    'collaboration', 'data', 'analysis', 'monitoring', 'security', 'notification',
    'schedule', 'sync', 'etl', 'analytics', 'main',
]

MIDDLEWARE = [
    'django_prometheus.middleware.PrometheusBeforeMiddleware',
    'common.middleware.ExceptionHandlerMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'audit.middleware.AuditMiddleware',
    'config.middleware.APILoggingMiddleware',
    'config.middleware.RequestTimingMiddleware',
    'django_prometheus.middleware.PrometheusAfterMiddleware',
]

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [], 'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
    ]},
}]

# Database
DATABASE_TYPE = os.getenv('DATABASE_TYPE', 'sqlite').lower()
if DATABASE_TYPE == 'sqlite' or os.getenv('POSTGRES_HOST') is None:
    DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}}
else:
    DATABASES = {'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('POSTGRES_DB', 'datamanagement'),
        'USER': os.environ.get('POSTGRES_USER', 'dmpuser'),
        'PASSWORD': os.environ.get('POSTGRES_PASSWORD', 'dmppassword'),
        'HOST': os.environ.get('POSTGRES_HOST', 'localhost'),
        'PORT': os.environ.get('POSTGRES_PORT', '5432'),
        'CONN_MAX_AGE': int(os.getenv('DB_CONN_MAX_AGE', '600')),
    }}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# CORS base — env-specific overrides in dev/prod
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = os.getenv('CORS_ALLOWED_ORIGINS', '').split(',') if os.getenv('CORS_ALLOWED_ORIGINS') else []

REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.AllowAny'],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': int(os.getenv('PAGE_SIZE', '50')),
    'DATETIME_FORMAT': '%Y-%m-%d %H:%M:%S',
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

# JWT
from datetime import timedelta
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=2),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
}

SPECTACULAR_SETTINGS = {
    'TITLE': 'Data Platform API',
    'DESCRIPTION': 'Production-grade ETL & Analytics Platform — Big Data Collaborative Management System V1.0',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
}

# Logging
LOG_DIR = BASE_DIR / 'logs'
if not LOG_DIR.exists():
    LOG_DIR.mkdir(parents=True, exist_ok=True)

LOGGING = {
    'version': 1, 'disable_existing_loggers': False,
    'formatters': {
        'verbose': {'format': '{asctime} | {levelname:8} | {name:20} | {process:d} | {thread:d} | {message}', 'style': '{', 'datefmt': '%Y-%m-%d %H:%M:%S'},
        'simple':  {'format': '{asctime} | {levelname:8} | {message}', 'style': '{', 'datefmt': '%Y-%m-%d %H:%M:%S'},
    },
    'handlers': {
        'console':    {'level': 'INFO', 'class': 'logging.StreamHandler', 'formatter': 'verbose'},
        'api_file':   {'level': 'INFO', 'class': 'logging.handlers.RotatingFileHandler', 'filename': LOG_DIR / 'api_requests.log', 'maxBytes': 10*1024*1024, 'backupCount': 10, 'formatter': 'verbose', 'encoding': 'utf-8'},
        'error_file': {'level': 'ERROR', 'class': 'logging.handlers.RotatingFileHandler', 'filename': LOG_DIR / 'errors.log', 'maxBytes': 10*1024*1024, 'backupCount': 10, 'formatter': 'verbose', 'encoding': 'utf-8'},
        'app_file':   {'level': 'INFO', 'class': 'logging.handlers.RotatingFileHandler', 'filename': LOG_DIR / 'app.log', 'maxBytes': 10*1024*1024, 'backupCount': 10, 'formatter': 'verbose', 'encoding': 'utf-8'},
    },
    'loggers': {
        'django':            {'handlers': ['console'], 'level': 'INFO', 'propagate': True},
        'django.db.backends':{'handlers': ['console'], 'level': 'WARNING', 'propagate': False},
        'api_logger':        {'handlers': ['console', 'api_file'], 'level': 'INFO', 'propagate': False},
        'api':               {'handlers': ['console', 'api_file', 'app_file', 'error_file'], 'level': 'INFO', 'propagate': False},
    },
}
