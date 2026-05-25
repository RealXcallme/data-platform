# -*- coding: utf-8 -*-
"""
Collaboration API Views - 协作模块API视图
处理评论、分享、用户等协作功能的API端点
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
class CurrentUserView(View):
    """获取当前用户信息"""

    def get(self, request):
        """GET /api/current-user"""
        try:
            user_id = request.GET.get('user_id', '10001')
            user_data = {
                'id': user_id,
                'username': 'admin',
                'display_name': 'Administrator',
                'email': 'admin@example.com',
                'avatar': 'https://api.dicebear.com/7.x/avataaars/svg?seed=admin',
                'department': '技术部',
                'role': 'admin',
                'permissions': ['read', 'write', 'delete', 'admin'],
                'last_login': datetime.now().isoformat(),
                'created_at': '2024-01-01T00:00:00Z'
            }
            return success_response(user_data, 'User retrieved successfully')
        except Exception as e:
            return error_response(f'Failed to get user: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class ProjectPermissionsView(View):
    """获取项目权限"""

    def get(self, request, project_id):
        """GET /api/projects/{id}/permissions"""
        try:
            permissions = {
                'project_id': project_id,
                'can_read': True,
                'can_write': True,
                'can_delete': False,
                'can_share': True,
                'can_manage_members': False,
                'roles': ['viewer', 'editor'],
                'assigned_role': 'editor'
            }
            return success_response(permissions, 'Permissions retrieved successfully')
        except Exception as e:
            return error_response(f'Failed to get permissions: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class CommentThreadView(View):
    """评论线程API"""

    def get(self, request, thread_id=None):
        """GET /api/comments/thread/{threadId}"""
        try:
            if thread_id:
                comments = [
                    {
                        'id': 'c001',
                        'thread_id': thread_id,
                        'content': '这是一个测试评论',
                        'author': {
                            'id': '10001',
                            'username': 'admin',
                            'display_name': 'Administrator',
                            'avatar': 'https://api.dicebear.com/7.x/avataaars/svg?seed=admin'
                        },
                        'created_at': '2024-01-15T10:30:00Z',
                        'updated_at': '2024-01-15T10:30:00Z',
                        'replies': [],
                        'likes': 5,
                        'is_edited': False
                    },
                    {
                        'id': 'c002',
                        'thread_id': thread_id,
                        'content': '回复：这是第二条评论',
                        'author': {
                            'id': '10002',
                            'username': 'user1',
                            'display_name': 'User One',
                            'avatar': 'https://api.dicebear.com/7.x/avataaars/svg?seed=user1'
                        },
                        'created_at': '2024-01-15T11:00:00Z',
                        'updated_at': '2024-01-15T11:00:00Z',
                        'replies': [],
                        'likes': 3,
                        'is_edited': False
                    }
                ]
                return success_response({
                    'thread_id': thread_id,
                    'comments': comments,
                    'total': len(comments),
                    'page': 1,
                    'page_size': 20
                }, 'Comments retrieved successfully')
            else:
                return error_response('Thread ID is required', 400)
        except Exception as e:
            return error_response(f'Failed to get comments: {str(e)}', 500)

    def post(self, request):
        """POST /api/comments"""
        try:
            data = json.loads(request.body) if request.body else {}

            comment = {
                'id': generate_id('c'),
                'content': data.get('content', ''),
                'thread_id': data.get('thread_id', ''),
                'author': {
                    'id': data.get('user_id', '10001'),
                    'username': data.get('username', 'admin'),
                    'display_name': data.get('display_name', 'Administrator'),
                    'avatar': data.get('avatar', 'https://api.dicebear.com/7.x/avataaars/svg?seed=admin')
                },
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
                'replies': [],
                'likes': 0,
                'is_edited': False
            }
            return success_response(comment, 'Comment created successfully', 201)
        except Exception as e:
            return error_response(f'Failed to create comment: {str(e)}', 500)

    def put(self, request, comment_id):
        """PUT /api/comments/{id}"""
        try:
            data = json.loads(request.body) if request.body else {}

            comment = {
                'id': comment_id,
                'content': data.get('content', ''),
                'updated_at': datetime.now().isoformat(),
                'is_edited': True
            }
            return success_response(comment, 'Comment updated successfully')
        except Exception as e:
            return error_response(f'Failed to update comment: {str(e)}', 500)

    def delete(self, request, comment_id):
        """DELETE /api/comments/{id}"""
        try:
            return success_response({'id': comment_id}, 'Comment deleted successfully')
        except Exception as e:
            return error_response(f'Failed to delete comment: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class UsersView(View):
    """用户列表API"""

    def get(self, request):
        """GET /api/users"""
        try:
            users = [
                {
                    'id': '10001',
                    'username': 'admin',
                    'display_name': 'Administrator',
                    'email': 'admin@example.com',
                    'avatar': 'https://api.dicebear.com/7.x/avataaars/svg?seed=admin',
                    'department': '技术部',
                    'status': 'active'
                },
                {
                    'id': '10002',
                    'username': 'user1',
                    'display_name': 'User One',
                    'email': 'user1@example.com',
                    'avatar': 'https://api.dicebear.com/7.x/avataaars/svg?seed=user1',
                    'department': '产品部',
                    'status': 'active'
                },
                {
                    'id': '10003',
                    'username': 'user2',
                    'display_name': 'User Two',
                    'email': 'user2@example.com',
                    'avatar': 'https://api.dicebear.com/7.x/avataaars/svg?seed=user2',
                    'department': '运营部',
                    'status': 'active'
                }
            ]

            keyword = request.GET.get('keyword', '')
            if keyword:
                users = [u for u in users if keyword.lower() in u['display_name'].lower()]

            return success_response({
                'users': users,
                'total': len(users),
                'page': 1,
                'page_size': 20
            }, 'Users retrieved successfully')
        except Exception as e:
            return error_response(f'Failed to get users: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class ShareView(View):
    """分享API"""

    def get(self, request, share_id=None):
        """GET /api/share/{shareId}"""
        try:
            if share_id:
                share_data = {
                    'id': share_id,
                    'type': 'dataset',
                    'resource_id': 'ds001',
                    'resource_name': '示例数据集',
                    'shared_by': {
                        'id': '10001',
                        'username': 'admin',
                        'display_name': 'Administrator'
                    },
                    'shared_with': [
                        {'id': '10002', 'username': 'user1', 'display_name': 'User One'},
                        {'id': '10003', 'username': 'user2', 'display_name': 'User Two'}
                    ],
                    'permissions': ['read'],
                    'created_at': '2024-01-15T10:00:00Z',
                    'expires_at': '2024-02-15T10:00:00Z',
                    'is_active': True
                }
                return success_response(share_data, 'Share retrieved successfully')
            else:
                shares = []
                return success_response({
                    'shares': shares,
                    'total': len(shares)
                }, 'Shares retrieved successfully')
        except Exception as e:
            return error_response(f'Failed to get share: {str(e)}', 500)

    def post(self, request):
        """POST /api/share/create"""
        try:
            data = json.loads(request.body) if request.body else {}

            share = {
                'id': generate_id('sh'),
                'type': data.get('type', 'dataset'),
                'resource_id': data.get('resource_id', ''),
                'resource_name': data.get('resource_name', ''),
                'shared_by': {
                    'id': data.get('user_id', '10001'),
                    'username': 'admin',
                    'display_name': 'Administrator'
                },
                'shared_with': data.get('shared_with', []),
                'permissions': data.get('permissions', ['read']),
                'created_at': datetime.now().isoformat(),
                'expires_at': data.get('expires_at', ''),
                'is_active': True
            }
            return success_response(share, 'Share created successfully', 201)
        except Exception as e:
            return error_response(f'Failed to create share: {str(e)}', 500)

    def delete(self, request, share_id):
        """DELETE /api/share/{shareId}"""
        try:
            return success_response({'id': share_id}, 'Share deleted successfully')
        except Exception as e:
            return error_response(f'Failed to delete share: {str(e)}', 500)
