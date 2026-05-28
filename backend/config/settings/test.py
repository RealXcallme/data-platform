"""Test Settings"""
from .base import *

DEBUG = False
ALLOWED_HOSTS = ['*']
CORS_ALLOW_ALL_ORIGINS = True

# SQLite in-memory for fast tests
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}

AUTH_PASSWORD_VALIDATORS = []

LOGGING['handlers']['console']['level'] = 'WARNING'
LOGGING['loggers']['api']['level'] = 'WARNING'
