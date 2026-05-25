from django.urls import path
from .views import (
    ScheduleTasksView,
    ScheduleHistoryView,
    TaskRetryView
)

urlpatterns = [
    path('tasks', ScheduleTasksView.as_view(), name='schedule-tasks'),
    path('history', ScheduleHistoryView.as_view(), name='schedule-history'),
    path('task/<str:task_id>/retry', TaskRetryView.as_view(), name='task-retry'),
]
