from django.urls import path
from . import views

urlpatterns = [
    path('check', views.check_permission),
    path('preview', views.permission_preview),
    path('roles', views.roles),
]
