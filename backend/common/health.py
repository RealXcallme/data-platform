# -*- coding: utf-8 -*-
"""Health check utilities for platform infrastructure."""
import logging
from django.core.cache import cache
from django.db import connections
from django.db.utils import OperationalError

logger = logging.getLogger('api')


def check_database():
    try:
        db_conn = connections['default']
        db_conn.cursor()
        return {'status': 'healthy', 'engine': db_conn.settings_dict['ENGINE']}
    except OperationalError as e:
        return {'status': 'unhealthy', 'error': str(e)[:200]}
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)[:200]}


def check_redis():
    try:
        cache.set('dmp:health:check', '1', 10)
        val = cache.get('dmp:health:check')
        if val == '1':
            cache.delete('dmp:health:check')
            return {'status': 'healthy'}
        return {'status': 'degraded', 'error': 'cache read mismatch'}
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)[:200]}


def check_celery():
    try:
        from config.celery import app as celery_app
        insp = celery_app.control.inspect(timeout=2)
        stats = insp.stats() if insp else None
        if stats:
            workers = len(stats)
            return {'status': 'healthy', 'workers': workers}
        return {'status': 'degraded', 'error': 'no workers online'}
    except ImportError:
        return {'status': 'not_configured', 'error': 'celery not installed'}
    except Exception as e:
        return {'status': 'unhealthy', 'error': str(e)[:200]}


def check_all():
    return {
        'database': check_database(),
        'redis': check_redis(),
        'celery': check_celery(),
    }
