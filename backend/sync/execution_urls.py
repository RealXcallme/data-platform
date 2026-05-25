from django.urls import path
from .execution_views import ExecutionListView, ExecutionStatsView, ExecutionTrendsView

urlpatterns = [
    path('', ExecutionListView.as_view(), name='execution-list'),
    path('stats/', ExecutionStatsView.as_view(), name='execution-stats'),
    path('trends/', ExecutionTrendsView.as_view(), name='execution-trends'),
]
