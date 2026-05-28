from django.urls import path
from .views import (
    ChannelListCreateView, ChannelDetailView, ChannelTestSendView,
    NotificationSendView, RecordListView,
)

urlpatterns = []

# 新路径：/api/v1/notifications/...（在 config/urls.py 单独挂载）
notifications_urlpatterns = [
    path('channels/', ChannelListCreateView.as_view(), name='notif-channel-list'),
    path('channels/<int:channel_id>/', ChannelDetailView.as_view(), name='notif-channel-detail'),
    path('channels/<int:channel_id>/test/', ChannelTestSendView.as_view(), name='notif-channel-test'),
    path('send/', NotificationSendView.as_view(), name='notif-send'),
    path('records/', RecordListView.as_view(), name='notif-record-list'),
]
