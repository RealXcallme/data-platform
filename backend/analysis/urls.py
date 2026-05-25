from django.urls import path
from .views import (
    LineageDataView,
    LineageMetadataScanView,
    PerformanceAnalysisView,
    QueryPlanView,
    DashboardDataView,
    AuditLogsView
)

urlpatterns = [
    path('lineage/data', LineageDataView.as_view(), name='lineage-data'),
    path('lineage/metadata/scan', LineageMetadataScanView.as_view(), name='lineage-metadata-scan'),
    path('performance/analysis', PerformanceAnalysisView.as_view(), name='performance-analysis'),
    path('query-plan/<str:query_id>', QueryPlanView.as_view(), name='query-plan'),
    path('dashboard/data', DashboardDataView.as_view(), name='dashboard-data'),
    path('audit/logs', AuditLogsView.as_view(), name='audit-logs'),
]
