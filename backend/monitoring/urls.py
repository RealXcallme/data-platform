from django.urls import path
from .views import (
    SyncMonitorView, HealthCheckSourcesView, HealthCheckConfigView,
    SystemHeartbeatView, SystemLogsView, LogArchiveView,
    HealthView, SystemMetricsView, ApiMetricsView,
    ScheduleStatusView, NotificationStatusView,
)

urlpatterns = [
    # 旧路径
    path('sync/monitor', SyncMonitorView.as_view(), name='sync-monitor'),
    path('health-check/sources', HealthCheckSourcesView.as_view(), name='health-check-sources'),
    path('health-check/config', HealthCheckConfigView.as_view(), name='health-check-config'),
    path('system/heartbeat', SystemHeartbeatView.as_view(), name='system-heartbeat'),
    path('system/logs', SystemLogsView.as_view(), name='system-logs'),
    path('logs/archive', LogArchiveView.as_view(), name='log-archive'),

    # 新路径
    path('health/', HealthView.as_view(), name='monitor-health'),
    path('metrics/system/', SystemMetricsView.as_view(), name='monitor-metrics-system'),
    path('metrics/api/', ApiMetricsView.as_view(), name='monitor-metrics-api'),
    path('schedule/status/', ScheduleStatusView.as_view(), name='monitor-schedule-status'),
    path('notification/status/', NotificationStatusView.as_view(), name='monitor-notification-status'),
]
