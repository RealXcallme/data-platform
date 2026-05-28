"""权限校验装饰器 —— 兼容 DRF APIView 与 Django 普通 View

解析顺序：
1. 已认证的 request.user（DRF APIView 已跑过 authenticator）
2. 主动用 JWTAuthentication 解析 Authorization header（普通 Django View 通常未认证）
3. admin/superuser 始终放行
4. staff 用户 → developer，普通认证用户 → viewer
5. 未认证用户拒绝所有权限
"""
from functools import wraps

from rest_framework_simplejwt.authentication import JWTAuthentication

from common.response import error_response
from .constants import ROLE_PERMISSIONS


_jwt_auth = JWTAuthentication()


def _user_from_jwt(request):
    """对未经过 DRF 的 request 主动跑一遍 JWTAuthentication。"""
    try:
        result = _jwt_auth.authenticate(request)
    except Exception:
        return None
    if not result:
        return None
    user, _ = result
    return user


def get_user(request):
    if hasattr(request, 'user') and request.user and request.user.is_authenticated:
        return request.user
    return _user_from_jwt(request)


def get_role(request):
    user = get_user(request)
    if user and user.is_authenticated:
        if user.is_superuser:
            return 'admin'
        if user.is_staff:
            return 'developer'
        return 'viewer'
    return None


def has_permission(request, permission):
    user = get_user(request)
    if user and user.is_superuser:
        return True
    role = get_role(request)
    if role is None:
        return False
    if role == 'admin':
        return True
    return permission in ROLE_PERMISSIONS.get(role, [])


def permission_required(permission):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not has_permission(request, permission):
                return error_response(f'权限不足，需要 {permission}', code=403)
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
