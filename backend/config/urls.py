"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information, please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home, name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.http import JsonResponse
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from datetime import datetime
from etl.run_views import ETLRunDetailView, ETLRunGraphView
from analytics.views import WidgetDetailView, WidgetDataView

urlpatterns = [
    path('health/', lambda r: JsonResponse({
        'status': 'ok', 'version': '1.0.0', 'timestamp': datetime.now().isoformat(),
        'services': {'db': 'ok', 'redis': 'ok'}
    }), name='health'),
    path('', include('django_prometheus.urls')),
    path('api/docs/swagger/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/docs/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    path('admin/', admin.site.urls),

    path(
        'api/v1/auth/',
        include('auth_api.urls')
    ),

    path(
        'api/v1/datasources/',
        include('data.datasource_urls')
    ),

    path(
        'api/v1/sync-tasks/',
        include('sync.urls')
    ),

    path(
        'api/v1/etl-flows/',
        include('etl.urls')
    ),

    path(
        'api/v1/etl-flows/',
        include('etl.run_urls')
    ),

    path(
        'api/v1/etl-runs/',
        include([
            path('<int:run_id>/', ETLRunDetailView.as_view(), name='etl-run-detail'),
            path('<int:run_id>/graph/', ETLRunGraphView.as_view(), name='etl-run-graph'),
        ])
    ),

    path(
        'api/v1/workspaces/',
        include('collaboration.workspace_urls')
    ),

    path(
        'api/v1/dashboards/',
        include('analytics.urls')
    ),

    path(
        'api/v1/widgets/',
        include([
            path('<int:widget_id>/', WidgetDetailView.as_view(), name='widget-detail'),
            path('<int:widget_id>/data/', WidgetDataView.as_view(), name='widget-data'),
        ])
    ),

    path(
        'api/v1/executions/',
        include('sync.execution_urls')
    ),

    path(
        'api/v1/announcements/',
        include('announcements.urls')
    ),

    path(
        'api/v1/audit-logs/',
        include('audit.urls')
    ),

    path(
        'api/v1/execution/',
        include('execution.urls')
    ),

    path(
        'api/v1/orchestration/',
        include('orchestration.urls')
    ),

    path(
        'api/v1/permissions/',
        include('permissions.urls')
    ),

    path(
        'api/',
        include('collaboration.urls')
    ),

    path(
        'api/v1/data/',
        include('data.urls')
    ),

    path(
        'api/v1/analysis/',
        include('analysis.urls')
    ),

    path(
        'api/v1/monitoring/',
        include('monitoring.urls')
    ),

    path(
        'api/v1/security/',
        include('security.urls')
    ),

    path(
        'api/v1/notification/',
        include('notification.urls')
    ),

    path(
        'api/v1/schedule/',
        include('schedule.urls')
    ),

    path(
        'api/',
        include('main.urls')
    ),
]
