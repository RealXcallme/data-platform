"""DRF-style RBAC Permission class.

Usage on DRF APIView:

    permission_classes = [IsAuthenticated, RBACPermission]
    permission_required = 'sync:view'

    # or per-method:
    permission_map = {
        'GET': 'sync:view',
        'POST': 'sync:create',
        'PUT': 'sync:update',
        'DELETE': 'sync:delete',
    }
"""
from rest_framework.permissions import BasePermission
from permissions.decorators import has_permission


class RBACPermission(BasePermission):

    def has_permission(self, request, view):
        perm = None
        if hasattr(view, 'permission_map'):
            perm = view.permission_map.get(request.method)
        if not perm and hasattr(view, 'permission_required'):
            perm = view.permission_required
        if not perm:
            return True
        if isinstance(perm, list):
            return any(has_permission(request, p) for p in perm)
        return has_permission(request, perm)
