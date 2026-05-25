from django.urls import path
from .views import (
    DingTalkTestView,
    WeChatTestView,
    EmailTestView,
    NotificationConfigView
)

urlpatterns = [
    path('dingtalk/test', DingTalkTestView.as_view(), name='dingtalk-test'),
    path('wechat/test', WeChatTestView.as_view(), name='wechat-test'),
    path('email/test', EmailTestView.as_view(), name='email-test'),
    path('config', NotificationConfigView.as_view(), name='notification-config'),
]
