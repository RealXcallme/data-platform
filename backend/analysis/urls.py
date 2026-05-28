from django.urls import path
from .views import (
    LineageDataView, LineageMetadataScanView, PerformanceAnalysisView,
    QueryPlanView, DashboardDataView, AuditLogsView,
    OverviewView, TrendsView, RecentActivityView,
)

urlpatterns = [
    # 旧路径（读真实数据）
    path('lineage/data', LineageDataView.as_view(), name='lineage-data'),
    path('lineage/metadata/scan', LineageMetadataScanView.as_view(), name='lineage-metadata-scan'),
    path('performance/analysis', PerformanceAnalysisView.as_view(), name='performance-analysis'),
    path('query-plan/<str:query_id>', QueryPlanView.as_view(), name='query-plan'),
    path('dashboard/data', DashboardDataView.as_view(), name='dashboard-data'),
    path('audit/logs', AuditLogsView.as_view(), name='audit-logs'),

    # 新路径
    path('overview/', OverviewView.as_view(), name='analysis-overview'),
    path('trends/', TrendsView.as_view(), name='analysis-trends'),
    path('recent-activity/', RecentActivityView.as_view(), name='analysis-recent-activity'),
]
