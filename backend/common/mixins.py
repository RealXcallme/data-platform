"""Common Mixins — PermissionMixin for Django plain View classes.

Usage on Django View:

    class MyListView(PermissionMixin, View):
        permission_map = {
            'GET': 'module:view',
            'POST': 'module:create',
        }


    class MyReadOnlyView(PermissionMixin, View):
        permission_required = 'module:view'
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from permissions.decorators import has_permission, get_user


@method_decorator(csrf_exempt, name='dispatch')
class PermissionMixin:
    permission_required = None
    permission_map = None

    def get_permission_required(self, method):
        if self.permission_map:
            return self.permission_map.get(method.upper())
        return self.permission_required

    def dispatch(self, request, *args, **kwargs):
        user = get_user(request)
        if user is None or not user.is_authenticated:
            return JsonResponse(
                {'code': 401, 'message': '身份认证凭据未提供。'},
                status=401,
            )
        request.user = user
        perm = self.get_permission_required(request.method)
        if perm is not None:
            if isinstance(perm, list):
                allowed = any(has_permission(request, p) for p in perm)
            else:
                allowed = has_permission(request, perm)
            if not allowed:
                return JsonResponse(
                    {'code': 403, 'message': '无权限访问此资源'},
                    status=403,
                )
        return super().dispatch(request, *args, **kwargs)
