from django.urls import path
from .views import (
    SyncTaskListView,
    SyncTaskDetailView,
    SyncTaskEnableView,
    SyncTaskDisableView,
    SyncTaskExecuteView,
    SyncTaskHistoryView,
)

urlpatterns = [
    path('', SyncTaskListView.as_view(), name='sync-task-list'),
    path('<int:task_id>/', SyncTaskDetailView.as_view(), name='sync-task-detail'),
    path('<int:task_id>/enable/', SyncTaskEnableView.as_view(), name='sync-task-enable'),
    path('<int:task_id>/disable/', SyncTaskDisableView.as_view(), name='sync-task-disable'),
    path('<int:task_id>/execute/', SyncTaskExecuteView.as_view(), name='sync-task-execute'),
    path('<int:task_id>/history/', SyncTaskHistoryView.as_view(), name='sync-task-history'),
]
