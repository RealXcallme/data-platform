from django.urls import path
from .views import DashboardListView, DashboardDetailView, WidgetListView, WidgetDetailView, WidgetDataView

urlpatterns = [
    path('', DashboardListView.as_view(), name='dashboard-list'),
    path('<int:db_id>/', DashboardDetailView.as_view(), name='dashboard-detail'),
    path('<int:db_id>/widgets/', WidgetListView.as_view(), name='widget-list'),
]
