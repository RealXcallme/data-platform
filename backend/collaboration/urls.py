# -*- coding: utf-8 -*-
"""
Collaboration App URLs - 协作模块URL路由配置
"""

from django.urls import path
from . import views

urlpatterns = [
    # 用户相关
    path('current-user', views.CurrentUserView.as_view(), name='current-user'),
    path('users', views.UsersView.as_view(), name='users'),

    # 项目权限
    path('projects/<str:project_id>/permissions', views.ProjectPermissionsView.as_view(), name='project-permissions'),

    # 评论相关
    path('comments/thread/<str:thread_id>', views.CommentThreadView.as_view(), name='comment-thread'),
    path('comments', views.CommentThreadView.as_view(), name='comments'),
    path('comments/<str:comment_id>', views.CommentThreadView.as_view(), name='comment-detail'),

    # 分享相关
    path('share/<str:share_id>', views.ShareView.as_view(), name='share'),
    path('share/create', views.ShareView.as_view(), name='share-create'),
]
