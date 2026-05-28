from django.urls import path
from .views import (
    AnnouncementListCreateView,
    AnnouncementDetailView,
    AnnouncementStatsView,
    MyAnnouncementsView,
    AnnouncementReadView,
    AnnouncementReceiptView,
)

urlpatterns = [
    path('my/', MyAnnouncementsView.as_view(), name='announcement_my'),
    path('', AnnouncementListCreateView.as_view(), name='announcement_list_create'),
    path('<int:pk>/stats/', AnnouncementStatsView.as_view(), name='announcement_stats'),
    path('<int:pk>/read/', AnnouncementReadView.as_view(), name='announcement_read'),
    path('<int:pk>/receipt/', AnnouncementReceiptView.as_view(), name='announcement_receipt'),
    path('<int:pk>/', AnnouncementDetailView.as_view(), name='announcement_detail'),
]
