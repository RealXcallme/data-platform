from django.urls import path
from . import views

urlpatterns = [
    path('tasks', views.execution_task_list),
    path('create', views.create_execution_task),
]
