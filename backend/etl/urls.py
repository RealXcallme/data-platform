from django.urls import path
from .views import ETLFlowListView, ETLFlowDetailView, ETLFlowValidateView
from .run_views import ETLFlowRunView, ETLFlowRunListView

urlpatterns = [
    path('', ETLFlowListView.as_view(), name='etl-flow-list'),
    path('<int:flow_id>/', ETLFlowDetailView.as_view(), name='etl-flow-detail'),
    path('<int:flow_id>/validate/', ETLFlowValidateView.as_view(), name='etl-flow-validate'),
    path('<int:flow_id>/run/', ETLFlowRunView.as_view(), name='etl-flow-run'),
    path('<int:flow_id>/runs/', ETLFlowRunListView.as_view(), name='etl-flow-run-list'),
]
