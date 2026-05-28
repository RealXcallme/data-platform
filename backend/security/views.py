# -*- coding: utf-8 -*-
"""Security — 基于 Django User、ROLE_PERMISSIONS、AuditLog 的真实视图。

严格脱敏：不返回 password / token / SECRET / env 等敏感字段。
"""
import logging
from datetime import datetime

from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from common.response import success_response, error_response, get_json_body
from permissions.constants import ROLE_PERMISSIONS
from audit.models import AuditLog

logger = logging.getLogger('api')


def _legacy_success(data=None, message='Success', code=200):
    return JsonResponse({
        'code': code, 'message': message, 'data': data or {},
        'timestamp': datetime.now().isoformat()
    })


def _legacy_error(message='Error', code=400):
    return JsonResponse({
        'code': code, 'message': message, 'errors': [],
        'timestamp': datetime.now().isoformat()
    }, status=code)


def _role_of(user):
    if not user or not user.is_authenticated:
        return 'guest'
    if user.is_superuser:
        return 'admin'
    if user.is_staff:
        return 'developer'
    return 'user'


def _safe_user(user):
    """脱敏的用户摘要——不含 password。"""
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'is_active': user.is_active,
        'is_staff': user.is_staff,
        'is_superuser': user.is_superuser,
        'role': _role_of(user),
        'last_login': user.last_login.isoformat() if user.last_login else None,
        'date_joined': user.date_joined.isoformat() if user.date_joined else None,
    }


# ============================================================
# 新版 RESTful：/api/v1/security/...
# ============================================================

class MeSecurityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        u = request.user
        role = _role_of(u)
        return success_response({
            'user': _safe_user(u),
            'role': role,
            'permissions': ROLE_PERMISSIONS.get(role, []),
        }, request=request)


class UserListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        qs = User.objects.all().order_by('-date_joined')
        total = qs.count()
        items = [_safe_user(u) for u in qs[(page - 1) * page_size: page * page_size]]
        return success_response({
            'items': items, 'total': total,
            'page': page, 'page_size': page_size,
        }, request=request)


class UserRoleUpdateView(APIView):
    """仅 admin/superuser 可修改用户角色与启用状态。

    PATCH /api/v1/security/user/{id}/role/
    body: { "role": "admin|developer|viewer", "is_active": true|false }
    """
    permission_classes = [IsAuthenticated]

    def patch(self, request, user_id):
        if not request.user.is_superuser:
            return error_response('仅超级管理员可修改用户权限', 403, request=request)
        try:
            target = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return error_response('用户不存在', 404, request=request)

        data = request.data or {}
        role = data.get('role')
        is_active = data.get('is_active')

        changed_fields = []
        if role is not None:
            if role not in ('admin', 'developer', 'viewer'):
                return error_response('无效角色，必须是 admin/developer/viewer', 400, request=request)
            new_super = role == 'admin'
            new_staff = role in ('admin', 'developer')
            if target.is_superuser != new_super:
                target.is_superuser = new_super
                changed_fields.append('is_superuser')
            if target.is_staff != new_staff:
                target.is_staff = new_staff
                changed_fields.append('is_staff')
        if is_active is not None:
            new_active = bool(is_active)
            if target.is_active != new_active:
                target.is_active = new_active
                changed_fields.append('is_active')

        if changed_fields:
            target.save(update_fields=changed_fields)

        new_role = _role_of(target)
        return success_response({
            'user': _safe_user(target),
            'role': new_role,
            'permissions': ROLE_PERMISSIONS.get(new_role, []),
            'changed_fields': changed_fields,
        }, '更新成功', request=request)


class RoleSummaryView(APIView):
    """枚举所有角色及其权限编码。"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        roles = []
        for role, perms in ROLE_PERMISSIONS.items():
            roles.append({
                'role': role,
                'permission_count': len(perms),
                'permissions': perms,
            })
        return success_response({'roles': roles, 'total': len(roles)}, request=request)


class SecurityAuditView(APIView):
    """认证/安全相关审计：path 包含 /auth/ 或 module 为 auth/security。"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 20))
        except (TypeError, ValueError):
            page, page_size = 1, 20
        qs = AuditLog.objects.filter(path__icontains='/auth/') | \
             AuditLog.objects.filter(module__in=('auth', 'security', 'permissions'))
        qs = qs.distinct().order_by('-created_at')
        total = qs.count()
        items = [a.to_dict() for a in qs[(page - 1) * page_size: page * page_size]]
        return success_response({
            'items': items, 'total': total,
            'page': page, 'page_size': page_size,
        }, request=request)


# ============================================================
# 旧版兼容：返回真实/可解释结构
# ============================================================

@method_decorator(csrf_exempt, name='dispatch')
class OrganizationStructureView(View):
    """V1.0 未引入部门表 —— 按 superuser/staff/user 三类分组。"""

    def get(self, request):
        try:
            groups = [
                {'department_id': 'admins', 'name': 'Administrators',
                 'members': User.objects.filter(is_superuser=True).count()},
                {'department_id': 'developers', 'name': 'Developers',
                 'members': User.objects.filter(is_staff=True, is_superuser=False).count()},
                {'department_id': 'users', 'name': 'Users',
                 'members': User.objects.filter(is_staff=False, is_superuser=False).count()},
            ]
            return _legacy_success({
                'structure': {'departments': groups,
                              'total_departments': len(groups),
                              'total_users': User.objects.count()},
                'updated_at': datetime.now().isoformat(),
            }, 'Organization structure retrieved successfully')
        except Exception:
            logger.exception('org structure failed')
            return _legacy_error('Failed to get organization structure', 500)


@method_decorator(csrf_exempt, name='dispatch')
class PolicySaveView(View):
    """V1.0 未引入策略表 —— 仅做参数校验并回执，不持久化。"""

    def post(self, request):
        try:
            data = get_json_body(request)
            policy_name = data.get('policy_name')
            if not policy_name:
                return _legacy_error('Missing required parameter: policy_name', 400)
            return _legacy_success({
                'policy_name': policy_name,
                'rules_count': len(data.get('rules', [])),
                'status': 'acknowledged',
                'persisted': False,
                'note': 'V1.0: policies are not persisted; use ROLE_PERMISSIONS in code.',
            }, 'Policy acknowledged', 201)
        except Exception:
            logger.exception('policy save failed')
            return _legacy_error('Failed to save policy', 500)


@method_decorator(csrf_exempt, name='dispatch')
class OrganizationTreeView(View):

    def get(self, request):
        try:
            tree = {
                'id': 'root', 'name': 'Organization',
                'children': [
                    {'id': 'admins', 'name': 'Administrators',
                     'count': User.objects.filter(is_superuser=True).count(),
                     'children': []},
                    {'id': 'developers', 'name': 'Developers',
                     'count': User.objects.filter(is_staff=True, is_superuser=False).count(),
                     'children': []},
                    {'id': 'users', 'name': 'Users',
                     'count': User.objects.filter(is_staff=False, is_superuser=False).count(),
                     'children': []},
                ],
            }
            return _legacy_success({
                'tree': tree,
                'updated_at': datetime.now().isoformat(),
            }, 'Organization tree retrieved successfully')
        except Exception:
            logger.exception('org tree failed')
            return _legacy_error('Failed to get organization tree', 500)


@method_decorator(csrf_exempt, name='dispatch')
class UserPermissionsView(View):

    def get(self, request, user_id):
        try:
            if not str(user_id).isdigit():
                return _legacy_error('Invalid user_id', 400)
            user = User.objects.filter(pk=int(user_id)).first()
            if not user:
                return _legacy_error('User not found', 404)
            role = _role_of(user)
            return _legacy_success({
                'user_id': user.id,
                'user': _safe_user(user),
                'role': role,
                'permissions': ROLE_PERMISSIONS.get(role, []),
                'last_updated': user.date_joined.isoformat() if user.date_joined else None,
            }, 'User permissions retrieved successfully')
        except Exception:
            logger.exception('user permissions failed')
            return _legacy_error('Failed to get user permissions', 500)


@method_decorator(csrf_exempt, name='dispatch')
class PermissionCheckView(View):

    def get(self, request, user_id):
        try:
            resource = request.GET.get('resource')
            action = request.GET.get('action')
            if not resource or not action:
                return _legacy_error('Missing required parameters: resource and action', 400)
            if not str(user_id).isdigit():
                return _legacy_error('Invalid user_id', 400)
            user = User.objects.filter(pk=int(user_id)).first()
            if not user:
                return _legacy_error('User not found', 404)
            role = _role_of(user)
            perm_code = f'{resource}:{action}'
            allowed = perm_code in ROLE_PERMISSIONS.get(role, [])
            return _legacy_success({
                'user_id': user.id, 'role': role,
                'resource': resource, 'action': action,
                'permission_code': perm_code,
                'allowed': allowed,
                'reason': 'Permission granted' if allowed else 'Permission denied',
            }, 'Permission check completed')
        except Exception:
            logger.exception('permission check failed')
            return _legacy_error('Permission check failed', 500)


@method_decorator(csrf_exempt, name='dispatch')
class ApprovalRequestView(View):
    """V1.0 未引入审批工作流，仅返回 pending 回执，不持久化。"""

    def post(self, request):
        try:
            data = get_json_body(request)
            for f in ('user_id', 'permission_type', 'scope'):
                if not data.get(f):
                    return _legacy_error('Missing required parameters', 400)
            return _legacy_success({
                'request_id': data.get('request_id', ''),
                'user_id': data['user_id'],
                'permission_type': data['permission_type'],
                'scope': data['scope'],
                'reason': data.get('reason', ''),
                'status': 'pending',
                'persisted': False,
                'note': 'V1.0: approval workflow not implemented; this is an acknowledgement only.',
            }, 'Approval request acknowledged', 201)
        except Exception:
            logger.exception('approval request failed')
            return _legacy_error('Failed to create approval request', 500)
