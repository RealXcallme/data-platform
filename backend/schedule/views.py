# -*- coding: utf-8 -*-
"""
Schedule Module API Views - 调度模块API视图
处理任务调度、执行历史、任务重试等功能的API端点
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
class ScheduleTasksView(View):
    """调度任务API"""

    def get(self, request):
        """获取调度任务列表"""
        try:
            status = request.GET.get('status')
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 50))

            tasks = [
                {
                    'task_id': 'task001',
                    'name': 'Daily Data Sync',
                    'cron_expression': '0 0 * * *',
                    'status': 'completed',
                    'last_run': '2024-01-15T00:00:00Z',
                    'next_run': '2024-01-16T00:00:00Z'
                },
                {
                    'task_id': 'task002',
                    'name': 'Hourly Report Generation',
                    'cron_expression': '0 * * * *',
                    'status': 'running',
                    'last_run': '2024-01-15T15:00:00Z',
                    'next_run': '2024-01-15T16:00:00Z'
                }
            ]

            # 如果指定了status，过滤任务
            if status:
                tasks = [t for t in tasks if t.get('status') == status]

            return success_response({
                'tasks': tasks,
                'total': len(tasks),
                'page': page,
                'page_size': page_size,
                'status': status
            }, 'Schedule tasks retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get schedule tasks: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class ScheduleHistoryView(View):
    """调度历史API"""

    def get(self, request):
        """获取任务执行历史"""
        try:
            task_id = request.GET.get('task_id')
            start_date = request.GET.get('start_date')
            end_date = request.GET.get('end_date')

            executions = [
                {
                    'execution_id': 'exec001',
                    'task_id': task_id or 'task001',
                    'status': 'completed',
                    'start_time': '2024-01-15T00:00:00Z',
                    'end_time': '2024-01-15T00:15:00Z',
                    'duration': 900
                },
                {
                    'execution_id': 'exec002',
                    'task_id': task_id or 'task001',
                    'status': 'failed',
                    'start_time': '2024-01-14T00:00:00Z',
                    'error': 'Database connection timeout'
                }
            ]

            return success_response({
                'executions': executions,
                'total': len(executions),
                'task_id': task_id,
                'start_date': start_date,
                'end_date': end_date
            }, 'Schedule history retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get schedule history: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class TaskRetryView(View):
    """任务重试API"""

    def post(self, request, task_id):
        """重试失败的任务"""
        try:
            execution_id = generate_id('retry')

            return success_response({
                'execution_id': execution_id,
                'task_id': task_id,
                'status': 'queued',
                'queued_at': datetime.now().isoformat()
            }, 'Task retry queued successfully', 201)

        except Exception as e:
            return error_response(f'Failed to queue task retry: {str(e)}', 500)
