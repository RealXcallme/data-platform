from django.urls import path
from .views import (
    OrganizationStructureView,
    PolicySaveView,
    OrganizationTreeView,
    UserPermissionsView,
    PermissionCheckView,
    ApprovalRequestView
)

urlpatterns = [
    path('organization/structure', OrganizationStructureView.as_view(), name='organization-structure'),
    path('policy/save', PolicySaveView.as_view(), name='policy-save'),
    path('organization/tree', OrganizationTreeView.as_view(), name='organization-tree'),
    path('user/<str:user_id>/permissions', UserPermissionsView.as_view(), name='user-permissions'),
    path('user/<str:user_id>/check-permission', PermissionCheckView.as_view(), name='permission-check'),
    path('approval/request', ApprovalRequestView.as_view(), name='approval-request'),
]
