from django.urls import path
from .views import announcement_list

urlpatterns = [
    path('list', announcement_list),
]
