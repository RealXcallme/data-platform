from django.urls import path
from .views import DashboardListView, DashboardDetailView, WidgetListView, WidgetDetailView, WidgetDataView
from .version_views import (
    VersionListCreateView, VersionDiffView, VersionRollbackView,
    ExportListCreateView, ShareListCreateView, ShareDetailView,
)

urlpatterns = [
    path('', DashboardListView.as_view(), name='dashboard-list'),
    path('<int:db_id>/', DashboardDetailView.as_view(), name='dashboard-detail'),
    path('<int:db_id>/widgets/', WidgetListView.as_view(), name='widget-list'),

    # B-12: versioning + export + share
    path('<int:dashboard_id>/versions/', VersionListCreateView.as_view(), name='dashboard-versions'),
    path('<int:dashboard_id>/versions/<int:version_id>/diff/', VersionDiffView.as_view(), name='dashboard-version-diff'),
    path('<int:dashboard_id>/versions/<int:version_id>/rollback/', VersionRollbackView.as_view(), name='dashboard-version-rollback'),
    path('<int:dashboard_id>/exports/', ExportListCreateView.as_view(), name='dashboard-exports'),
    path('<int:dashboard_id>/shares/', ShareListCreateView.as_view(), name='dashboard-shares'),
    path('<int:dashboard_id>/shares/<int:share_id>/', ShareDetailView.as_view(), name='dashboard-share-detail'),
]
