from django.urls import path
from .workspace_views import WorkspaceListView, WorkspaceDetailView
from .member_views import MemberListView, MemberDetailView
from .announcement_views import AnnouncementListView, AnnouncementDetailView
from .comment_views import CommentListView
from .task_views import TaskListView, TaskDetailView
from .resource_views import ResourceListView, ResourceDetailView

urlpatterns = [
    path('', WorkspaceListView.as_view(), name='workspace-list'),
    path('<int:ws_id>/', WorkspaceDetailView.as_view(), name='workspace-detail'),
    path('<int:ws_id>/members/', MemberListView.as_view(), name='member-list'),
    path('<int:ws_id>/members/<int:member_id>/', MemberDetailView.as_view(), name='member-detail'),
    path('<int:ws_id>/announcements/', AnnouncementListView.as_view(), name='announcement-list'),
    path('<int:ws_id>/announcements/<int:ann_id>/', AnnouncementDetailView.as_view(), name='announcement-detail'),
    path('<int:ws_id>/comments/', CommentListView.as_view(), name='comment-list'),
    path('<int:ws_id>/tasks/', TaskListView.as_view(), name='task-list'),
    path('<int:ws_id>/tasks/<int:task_id>/', TaskDetailView.as_view(), name='task-detail'),
    path('<int:ws_id>/resources/', ResourceListView.as_view(), name='resource-list'),
    path('<int:ws_id>/resources/<int:resource_id>/', ResourceDetailView.as_view(), name='resource-detail'),
]
