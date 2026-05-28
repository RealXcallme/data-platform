# -*- coding: utf-8 -*-
"""Celery Application Configuration."""
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.production')

app = Celery('config')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()

app.conf.beat_schedule = {
    'cleanup-expired-caches': {
        'task': 'common.tasks.cleanup_expired_caches',
        'schedule': crontab(hour=3, minute=0),
    },
    'sync-task-scheduler': {
        'task': 'common.tasks.check_pending_schedules',
        'schedule': crontab(minute='*/5'),
    },
}
