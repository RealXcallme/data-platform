"""权限校验装饰器 —— JWT user → X-Role header fallback"""
from functools import wraps
from common.response import error_response
from .constants import ROLE_PERMISSIONS


def get_role(request):
    """从 request 中解析角色：JWT user > X-Role header > developer"""
    # JWT authenticated user
    if hasattr(request, 'user') and request.user and request.user.is_authenticated:
        if request.user.is_superuser:
            return 'admin'
        # Optional: store role in user profile
    # Fallback: X-Role header (dev/test)
    role = request.headers.get('X-Role', '')
    if role:
        return role
    return 'developer'


def has_permission(request, permission):
    """检查当前用户是否拥有指定权限"""
    role = get_role(request)
    if role == 'admin':
        return True
    allowed = ROLE_PERMISSIONS.get(role, [])
    return permission in allowed


def permission_required(permission):
    """视图装饰器"""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not has_permission(request, permission):
                return error_response(f'权限不足，需要 {permission}', code=403)
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
