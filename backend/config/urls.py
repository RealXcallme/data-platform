"""
URL configuration for config project.
"""
import os
from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include
from django.conf import settings
from rest_framework.permissions import AllowAny
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from datetime import datetime
from etl.run_views import ETLRunDetailView, ETLRunGraphView
from analytics.views import WidgetDetailView, WidgetDataView
from schedule.urls import schedules_urlpatterns
from notification.urls import notifications_urlpatterns
from access_control.urls import policies_urlpatterns, rules_urlpatterns
from announcements.urls import urlpatterns as announcements_urlpatterns
from common.health import check_all


def health_view(request):
    services = check_all()
    overall = all(s['status'] == 'healthy' for s in services.values())
    return JsonResponse({
        'status': 'ok' if overall else 'degraded',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat(),
        'services': services,
    })


urlpatterns = [
    path('health/', health_view, name='health'),
    path('', include('django_prometheus.urls')),
    path('admin/', admin.site.urls),

    path('api/v1/auth/', include('auth_api.urls')),
    path('api/v1/datasources/', include('data.datasource_urls')),
    path('api/v1/sync-tasks/', include('sync.urls')),
    path('api/v1/etl-flows/', include('etl.urls')),
    path('api/v1/etl-runs/', include([
        path('<int:run_id>/', ETLRunDetailView.as_view(), name='etl-run-detail'),
        path('<int:run_id>/graph/', ETLRunGraphView.as_view(), name='etl-run-graph'),
    ])),
    path('api/v1/workspaces/', include('collaboration.workspace_urls')),
    path('api/v1/dashboards/', include('analytics.urls')),
    path('api/v1/widgets/', include([
        path('<int:widget_id>/', WidgetDetailView.as_view(), name='widget-detail'),
        path('<int:widget_id>/data/', WidgetDataView.as_view(), name='widget-data'),
    ])),
    path('api/v1/executions/', include('sync.execution_urls')),
    path('api/v1/audit-logs/', include('audit.urls')),
    path('api/', include('collaboration.urls')),
    path('api/v1/data/', include('data.urls')),
    path('api/v1/analysis/', include('analysis.urls')),
    path('api/v1/monitoring/', include('monitoring.urls')),
    path('api/v1/security/', include('security.urls')),
    path('api/v1/schedules/', include((schedules_urlpatterns, 'schedules'))),
    path('api/v1/notifications/', include((notifications_urlpatterns, 'notifications'))),
    path('api/v1/department-isolation-policies/', include((policies_urlpatterns, 'access_control_policies'))),
    path('api/v1/resource-access-rules/', include((rules_urlpatterns, 'access_control_rules'))),
    path('api/v1/announcements/', include((announcements_urlpatterns, 'announcements'))),
]

if getattr(settings, 'ENABLE_API_DOCS', False):
    urlpatterns += [
        path('api/schema/', SpectacularAPIView.as_view(permission_classes=[AllowAny]), name='schema'),
        path('api/docs/swagger/', SpectacularSwaggerView.as_view(url_name='schema', permission_classes=[AllowAny]), name='swagger-ui'),
        path('api/docs/redoc/', SpectacularRedocView.as_view(url_name='schema', permission_classes=[AllowAny]), name='redoc'),
    ]
