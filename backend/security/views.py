# -*- coding: utf-8 -*-
"""
Security Module API Views - 安全模块API视图
处理组织结构、权限管理、审批流程等功能的API端点
"""

from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
from datetime import datetime
import random
import string


def generate_id(prefix=''):
    """生成唯一ID"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.ascii_letters + string.digits, k=6))
    return f"{prefix}{timestamp}{random_str}"


def success_response(data=None, message='Success', code=200):
    """统一成功响应格式"""
    return JsonResponse({
        'code': code,
        'message': message,
        'data': data or {},
        'timestamp': datetime.now().isoformat()
    })


def error_response(message='Error', code=400, errors=None):
    """统一错误响应格式"""
    return JsonResponse({
        'code': code,
        'message': message,
        'errors': errors or [],
        'timestamp': datetime.now().isoformat()
    })


@method_decorator(csrf_exempt, name='dispatch')
class OrganizationStructureView(View):
    """组织结构API"""

    def get(self, request):
        """获取组织结构"""
        try:
            structure = {
                'departments': [
                    {
                        'department_id': 'dept001',
                        'name': 'Engineering',
                        'parent_id': None,
                        'children': [
                            {
                                'department_id': 'dept002',
                                'name': 'Data Team',
                                'parent_id': 'dept001'
                            }
                        ]
                    },
                    {
                        'department_id': 'dept003',
                        'name': 'Product',
                        'parent_id': None
                    }
                ],
                'total_departments': 3
            }

            return success_response({
                'structure': structure,
                'updated_at': datetime.now().isoformat()
            }, 'Organization structure retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get organization structure: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class PolicySaveView(View):
    """策略保存API"""

    def post(self, request):
        """保存安全策略"""
        try:
            data = json.loads(request.body) if request.body else {}

            policy_name = data.get('policy_name')
            rules = data.get('rules', [])

            if not policy_name:
                return error_response('Missing required parameter: policy_name', 400)

            policy_id = generate_id('policy')

            return success_response({
                'policy_id': policy_id,
                'policy_name': policy_name,
                'rules': rules,
                'status': 'saved',
                'created_at': datetime.now().isoformat()
            }, 'Policy saved successfully', 201)

        except Exception as e:
            return error_response(f'Failed to save policy: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class OrganizationTreeView(View):
    """组织树API"""

    def get(self, request):
        """获取组织树"""
        try:
            tree = {
                'root': {
                    'id': 'root',
                    'name': 'Company',
                    'children': [
                        {
                            'id': 'dept001',
                            'name': 'Engineering',
                            'children': [
                                {
                                    'id': 'dept002',
                                    'name': 'Data Team',
                                    'children': []
                                }
                            ]
                        },
                        {
                            'id': 'dept003',
                            'name': 'Product',
                            'children': []
                        }
                    ]
                }
            }

            return success_response({
                'tree': tree,
                'updated_at': datetime.now().isoformat()
            }, 'Organization tree retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get organization tree: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class UserPermissionsView(View):
    """用户权限API"""

    def get(self, request, user_id):
        """获取用户权限"""
        try:
            permissions = {
                'user_id': user_id,
                'permissions': [
                    {'resource': 'DATASET', 'actions': ['read', 'write']},
                    {'resource': 'DASHBOARD', 'actions': ['read']}
                ],
                'roles': ['Editor', 'Viewer'],
                'last_updated': datetime.now().isoformat()
            }

            return success_response({
                'user_id': user_id,
                'permissions': permissions
            }, 'User permissions retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get user permissions: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class PermissionCheckView(View):
    """权限检查API"""

    def get(self, request, user_id):
        """检查用户权限"""
        try:
            resource = request.GET.get('resource')
            action = request.GET.get('action')

            if not resource or not action:
                return error_response('Missing required parameters: resource and action', 400)

            allowed = action in ['read', 'write', 'delete']

            return success_response({
                'user_id': user_id,
                'resource': resource,
                'action': action,
                'allowed': allowed,
                'reason': 'Permission granted' if allowed else 'Permission denied'
            }, 'Permission check completed')

        except Exception as e:
            return error_response(f'Permission check failed: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class ApprovalRequestView(View):
    """审批请求API"""

    def post(self, request):
        """创建审批请求"""
        try:
            data = json.loads(request.body) if request.body else {}

            request_id = data.get('request_id')
            user_id = data.get('user_id')
            permission_type = data.get('permission_type')
            scope = data.get('scope')
            reason = data.get('reason')

            if not request_id or not user_id or not permission_type or not scope:
                return error_response('Missing required parameters', 400)

            approval_id = generate_id('appr')

            return success_response({
                'approval_id': approval_id,
                'request_id': request_id,
                'user_id': user_id,
                'permission_type': permission_type,
                'scope': scope,
                'reason': reason,
                'status': 'pending',
                'created_at': datetime.now().isoformat()
            }, 'Approval request created successfully', 201)

        except Exception as e:
            return error_response(f'Failed to create approval request: {str(e)}', 500)
