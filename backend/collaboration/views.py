# -*- coding: utf-8 -*-
"""Collaboration legacy endpoints — V1.0 真实化 / 弃用迁移.

工作空间下的真实评论/任务/资源走 collaboration.workspace_urls (workspaces/<id>/...)。
本文件下的顶层 /api/comments、/api/users、/api/share、/api/current-user 是早期接口，
V1.0 改为读真实 User 表 (CurrentUser/Users) 或返回 501（评论/分享）。
"""
import logging
from datetime import datetime

from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from permissions.constants import ROLE_PERMISSIONS

logger = logging.getLogger('api')


def success_response(data=None, message='Success', code=200):
    return JsonResponse({
        'code': code, 'message': message,
        'data': data if data is not None else {},
        'timestamp': datetime.now().isoformat(),
    })


def error_response(message='Error', code=400, errors=None):
    return JsonResponse({
        'code': code, 'message': message,
        'errors': errors or [],
        'timestamp': datetime.now().isoformat(),
    }, status=code)


def _not_implemented(feature, hint=''):
    return JsonResponse({
        'code': 501, 'message': f'{feature} 在 V1.0 中未实现',
        'data': {}, 'feature': feature, 'hint': hint,
        'timestamp': datetime.now().isoformat(),
    }, status=501)


def _role_of(user):
    if not user or not user.is_authenticated:
        return 'guest'
    if user.is_superuser:
        return 'admin'
    if user.is_staff:
        return 'developer'
    return 'viewer'


def _safe_user(u):
    return {
        'id': u.id,
        'username': u.username,
        'display_name': u.first_name or u.username,
        'email': u.email,
        'is_active': u.is_active,
        'role': _role_of(u),
    }


@method_decorator(csrf_exempt, name='dispatch')
class CurrentUserView(View):
    """GET /api/current-user — 真实读 request.user (JWT)."""
    def get(self, request):
        from rest_framework_simplejwt.authentication import JWTAuthentication
        try:
            res = JWTAuthentication().authenticate(request)
            user = res[0] if res else None
        except Exception:
            user = None
        if not user:
            return error_response('未登录', 401)
        role = _role_of(user)
        return success_response({
            **_safe_user(user),
            'role': role,
            'permissions': ROLE_PERMISSIONS.get(role, []),
            'last_login': user.last_login.isoformat() if user.last_login else None,
        })


@method_decorator(csrf_exempt, name='dispatch')
class ProjectPermissionsView(View):
    """V1.0 不维护"项目"实体，按当前用户角色返回可执行操作集。"""
    def get(self, request, project_id):
        from rest_framework_simplejwt.authentication import JWTAuthentication
        try:
            res = JWTAuthentication().authenticate(request)
            user = res[0] if res else None
        except Exception:
            user = None
        role = _role_of(user)
        perms = ROLE_PERMISSIONS.get(role, [])
        return success_response({
            'project_id': project_id,
            'role': role,
            'permissions': perms,
            'can_read': bool(perms),
            'can_write': any(p.endswith(':create') or p.endswith(':update') for p in perms),
            'can_delete': any(p.endswith(':delete') for p in perms),
            'note': 'V1.0 未实现项目级隔离；权限按全局角色返回。',
        })


@method_decorator(csrf_exempt, name='dispatch')
class CommentThreadView(View):
    """顶层评论端点 — V1.0 已弃用，改用 /api/v1/workspaces/<ws_id>/comments/."""
    def get(self, request, thread_id=None):
        return _not_implemented(
            '顶层 Comment Thread',
            hint='请使用 /api/v1/workspaces/<ws_id>/comments/',
        )

    def post(self, request):
        return _not_implemented(
            '顶层 Comment Create',
            hint='请使用 POST /api/v1/workspaces/<ws_id>/comments/',
        )

    def put(self, request, comment_id):
        return _not_implemented('顶层 Comment Update')

    def delete(self, request, comment_id):
        return _not_implemented('顶层 Comment Delete')


@method_decorator(csrf_exempt, name='dispatch')
class UsersView(View):
    """GET /api/users — 真实读 Django User 表，脱敏。"""
    def get(self, request):
        try:
            keyword = request.GET.get('keyword', '').strip()
            qs = User.objects.all().order_by('-date_joined')
            if keyword:
                qs = qs.filter(username__icontains=keyword) | qs.filter(first_name__icontains=keyword)
            try:
                page = max(1, int(request.GET.get('page', 1)))
                page_size = max(1, min(100, int(request.GET.get('page_size', 20))))
            except (TypeError, ValueError):
                page, page_size = 1, 20
            total = qs.count()
            items = [_safe_user(u) for u in qs[(page - 1) * page_size: page * page_size]]
            return success_response({
                'users': items, 'items': items,
                'total': total, 'page': page, 'page_size': page_size,
            }, 'Users retrieved successfully')
        except Exception:
            logger.exception('users list failed')
            return error_response('Failed to get users', 500)


@method_decorator(csrf_exempt, name='dispatch')
class ShareView(View):
    """共享链接 — V1.0 未实现持久化分享。"""
    def get(self, request, share_id=None):
        return _not_implemented(
            '资源分享 (Share)',
            hint='V1.0 通过 /api/v1/workspaces/<id>/resources/ 进行工作空间内共享',
        )

    def post(self, request):
        return _not_implemented('资源分享创建')

    def delete(self, request, share_id):
        return _not_implemented('资源分享删除')
