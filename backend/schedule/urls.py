from django.urls import path
from .views import (
    ScheduleListCreateView, ScheduleDetailView,
    ScheduleEnableView, ScheduleDisableView,
    ScheduleTriggerView, ScheduleExecutionListView,
)

urlpatterns = []

# /api/v1/schedules/ 下的 RESTful 路由（在 config/urls.py 单独挂载）
schedules_urlpatterns = [
    path('', ScheduleListCreateView.as_view(), name='schedule-list'),
    path('<int:schedule_id>/', ScheduleDetailView.as_view(), name='schedule-detail'),
    path('<int:schedule_id>/enable/', ScheduleEnableView.as_view(), name='schedule-enable'),
    path('<int:schedule_id>/disable/', ScheduleDisableView.as_view(), name='schedule-disable'),
    path('<int:schedule_id>/trigger/', ScheduleTriggerView.as_view(), name='schedule-trigger'),
    path('<int:schedule_id>/executions/', ScheduleExecutionListView.as_view(), name='schedule-executions'),
]
