from django.urls import path
from .run_views import ETLFlowRunView, ETLFlowRunListView, ETLRunDetailView, ETLRunGraphView

urlpatterns = [
    path('<int:flow_id>/run/', ETLFlowRunView.as_view(), name='etl-flow-run'),
    path('<int:flow_id>/runs/', ETLFlowRunListView.as_view(), name='etl-flow-run-list'),
    # etl-runs is a separate namespace
]
