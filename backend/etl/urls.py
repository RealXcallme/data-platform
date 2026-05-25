from django.urls import path
from .views import ETLFlowListView, ETLFlowDetailView, ETLFlowValidateView

urlpatterns = [
    path('', ETLFlowListView.as_view(), name='etl-flow-list'),
    path('<int:flow_id>/', ETLFlowDetailView.as_view(), name='etl-flow-detail'),
    path('<int:flow_id>/validate/', ETLFlowValidateView.as_view(), name='etl-flow-validate'),
]
