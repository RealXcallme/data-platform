from django.urls import path
from .views import (
    SyncMonitorView,
    HealthCheckSourcesView,
    HealthCheckConfigView,
    SystemHeartbeatView,
    SystemLogsView,
    LogArchiveView
)

urlpatterns = [
    path('sync/monitor', SyncMonitorView.as_view(), name='sync-monitor'),
    path('health-check/sources', HealthCheckSourcesView.as_view(), name='health-check-sources'),
    path('health-check/config', HealthCheckConfigView.as_view(), name='health-check-config'),
    path('system/heartbeat', SystemHeartbeatView.as_view(), name='system-heartbeat'),
    path('system/logs', SystemLogsView.as_view(), name='system-logs'),
    path('logs/archive', LogArchiveView.as_view(), name='log-archive'),
]
