from django.urls import path
from .views import (
    OrganizationStructureView, PolicySaveView, OrganizationTreeView,
    UserPermissionsView, PermissionCheckView, ApprovalRequestView,
    MeSecurityView, UserListView, RoleSummaryView, SecurityAuditView,
    UserRoleUpdateView,
)

urlpatterns = [
    path('organization/structure', OrganizationStructureView.as_view(), name='organization-structure'),
    path('policy/save', PolicySaveView.as_view(), name='policy-save'),
    path('organization/tree', OrganizationTreeView.as_view(), name='organization-tree'),
    path('user/<str:user_id>/permissions', UserPermissionsView.as_view(), name='user-permissions'),
    path('user/<str:user_id>/check-permission', PermissionCheckView.as_view(), name='permission-check'),
    path('user/<int:user_id>/role/', UserRoleUpdateView.as_view(), name='user-role-update'),
    path('approval/request', ApprovalRequestView.as_view(), name='approval-request'),

    path('me/', MeSecurityView.as_view(), name='security-me'),
    path('users/', UserListView.as_view(), name='security-user-list'),
    path('roles/', RoleSummaryView.as_view(), name='security-role-summary'),
    path('audit/', SecurityAuditView.as_view(), name='security-audit'),
]
