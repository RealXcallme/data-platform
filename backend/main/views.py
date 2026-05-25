# -*- coding: utf-8 -*-
"""
Main Module API Views - 其他通用API视图
处理执行任务、维度层级等其他通用功能的API端点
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
class ExecutionTasksView(View):
    """执行任务列表API"""

    def get(self, request):
        """获取执行任务列表"""
        try:
            status = request.GET.get('status')
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 50))

            tasks = [
                {
                    'task_id': 'exec001',
                    'name': 'Data Extraction Task',
                    'status': 'running',
                    'progress': 65,
                    'start_time': '2024-01-15T10:00:00Z',
                    'estimated_end': '2024-01-15T11:00:00Z'
                },
                {
                    'task_id': 'exec002',
                    'name': 'Report Generation Task',
                    'status': 'completed',
                    'progress': 100,
                    'start_time': '2024-01-15T09:00:00Z',
                    'end_time': '2024-01-15T09:30:00Z'
                },
                {
                    'task_id': 'exec003',
                    'name': 'Data Import Task',
                    'status': 'failed',
                    'progress': 45,
                    'start_time': '2024-01-15T08:00:00Z',
                    'error': 'Connection timeout'
                }
            ]

            if status:
                tasks = [t for t in tasks if t.get('status') == status]

            return success_response({
                'tasks': tasks,
                'total': len(tasks),
                'page': page,
                'page_size': page_size,
                'status': status
            }, 'Execution tasks retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get execution tasks: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class HierarchyDimensionView(View):
    """维度层级API"""

    def get(self, request, dimension_id):
        """获取维度层级结构"""
        try:
            hierarchy = {
                'dimension_id': dimension_id,
                'name': 'Geography',
                'levels': [
                    {
                        'level': 1,
                        'name': 'Continent',
                        'members': ['Asia', 'Europe', 'America']
                    },
                    {
                        'level': 2,
                        'name': 'Country',
                        'members': ['China', 'USA', 'UK']
                    },
                    {
                        'level': 3,
                        'name': 'City',
                        'members': ['Beijing', 'Shanghai', 'New York']
                    }
                ],
                'total_levels': 3
            }

            return success_response({
                'dimension_id': dimension_id,
                'hierarchy': hierarchy
            }, 'Hierarchy dimension retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get hierarchy dimension: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class RollbackLogsView(View):
    """回滚日志API"""

    def get(self, request):
        """获取回滚日志"""
        try:
            dataset_id = request.GET.get('dataset_id')
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 50))

            logs = [
                {
                    'log_id': 'rollback001',
                    'dataset_id': dataset_id or 'ds001',
                    'version_id': 'v001',
                    'action': 'rollback',
                    'user_id': 'admin',
                    'timestamp': '2024-01-15T10:30:00Z',
                    'status': 'completed',
                    'affected_rows': 1500
                },
                {
                    'log_id': 'rollback002',
                    'dataset_id': dataset_id or 'ds001',
                    'version_id': 'v002',
                    'action': 'rollback',
                    'user_id': 'user1',
                    'timestamp': '2024-01-14T14:20:00Z',
                    'status': 'completed',
                    'affected_rows': 2300
                }
            ]

            return success_response({
                'logs': logs,
                'total': len(logs),
                'page': page,
                'page_size': page_size,
                'dataset_id': dataset_id
            }, 'Rollback logs retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get rollback logs: {str(e)}', 500)
