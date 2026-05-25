from django.urls import path
from .views import (
    ExecutionTasksView,
    HierarchyDimensionView,
    RollbackLogsView
)

urlpatterns = [
    path('execution/tasks', ExecutionTasksView.as_view(), name='execution-tasks'),
    path('hierarchies/<str:dimension_id>', HierarchyDimensionView.as_view(), name='hierarchy-dimension'),
    path('rollback-logs', RollbackLogsView.as_view(), name='rollback-logs'),
]
