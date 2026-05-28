from django.urls import path
from . import views

urlpatterns = [
    path('workflows', views.workflow_list),

    path(
        'workflows/create',
        views.create_workflow
    ),

    path(
        'workflows/<int:workflow_id>',
        views.workflow_detail
    ),
]
