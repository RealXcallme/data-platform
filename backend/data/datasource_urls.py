from django.urls import path
from .datasource_views import (
    DataSourceListView,
    DataSourceDetailView,
    DataSourceTestConnectionView,
    DataSourceHealthView,
)

urlpatterns = [
    path('', DataSourceListView.as_view(), name='datasource-list'),
    path('<int:ds_id>/', DataSourceDetailView.as_view(), name='datasource-detail'),
    path('<int:ds_id>/test/', DataSourceTestConnectionView.as_view(), name='datasource-test'),
    path('health/', DataSourceHealthView.as_view(), name='datasource-health'),
]
