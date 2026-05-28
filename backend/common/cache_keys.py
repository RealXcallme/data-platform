# -*- coding: utf-8 -*-
"""Unified Redis cache key naming for the Data Platform."""

CACHE_PREFIX = 'dmp'


def _k(key):
    return f'{CACHE_PREFIX}:{key}'


# === Execution ===
EXECUTION_STATS = _k('execution:stats')
EXECUTION_TRENDS = _k('execution:trends')
EXECUTION_LIST = _k('execution:list')


def execution_stats_key():
    return EXECUTION_STATS


def execution_trends_key(days=7):
    return f'{EXECUTION_TRENDS}:{days}d'


def execution_list_key(page=1, page_size=20):
    return f'{EXECUTION_LIST}:p{page}_ps{page_size}'


def execution_detail_key(task_id):
    return _k(f'execution:{task_id}')


# === Monitor Dashboard ===
MONITOR_DASHBOARD = _k('monitor:dashboard')
MONITOR_METRICS = _k('monitor:metrics')
MONITOR_API_METRICS = _k('monitor:api_metrics')


def monitor_dashboard_key():
    return MONITOR_DASHBOARD


def monitor_metrics_key():
    return MONITOR_METRICS


def monitor_api_metrics_key(hours=24):
    return f'{MONITOR_API_METRICS}:{hours}h'


# === DataSource Health ===
DATASOURCE_HEALTH = _k('datasource:health')
DATASOURCE_DETAIL = _k('datasource:detail')


def datasource_health_key():
    return DATASOURCE_HEALTH


def datasource_detail_key(ds_id):
    return f'{DATASOURCE_DETAIL}:{ds_id}'


# === Schedule ===
SCHEDULE_LIST = _k('schedule:list')
SCHEDULE_DETAIL = _k('schedule:detail')


def schedule_list_key():
    return SCHEDULE_LIST


def schedule_detail_key(schedule_id):
    return f'{SCHEDULE_DETAIL}:{schedule_id}'


# === Notification ===
NOTIFICATION_CHANNELS = _k('notification:channels')
NOTIFICATION_RECORDS = _k('notification:records')


def notification_channels_key():
    return NOTIFICATION_CHANNELS


def notification_records_key():
    return NOTIFICATION_RECORDS


# === Cache TTLs (seconds) ===
TTL_SHORT = 60
TTL_MEDIUM = 300
TTL_LONG = 1800
TTL_DAILY = 86400


def get_ttl(category='medium'):
    mapping = {
        'short': TTL_SHORT,
        'medium': TTL_MEDIUM,
        'long': TTL_LONG,
        'daily': TTL_DAILY,
    }
    return mapping.get(category, TTL_MEDIUM)


# === Invalidation helpers ===
INVALIDATION_PATTERNS = {
    'execution': [EXECUTION_STATS, EXECUTION_TRENDS, EXECUTION_LIST],
    'datasource': [DATASOURCE_HEALTH],
    'schedule': [SCHEDULE_LIST],
    'notification': [NOTIFICATION_CHANNELS, NOTIFICATION_RECORDS],
    'monitor': [MONITOR_DASHBOARD, MONITOR_METRICS],
}


def get_invalidation_keys(category):
    return INVALIDATION_PATTERNS.get(category, [])
