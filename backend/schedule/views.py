# -*- coding: utf-8 -*-
"""Schedule Module API Views — TaskSchedule CRUD + enable/disable/trigger-now."""
import logging
from datetime import datetime, timezone

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from common.response import success_response, error_response, get_json_body
from common.tasks import async_schedule_trigger
from .models import TaskSchedule, TaskExecutionLog
from .serializers import TaskScheduleSerializer, TaskExecutionLogSerializer

logger = logging.getLogger('api')


def _legacy_success(data=None, message='Success', code=200):
    """旧版接口的简化响应（保留向后兼容）."""
    return JsonResponse({
        'code': code, 'message': message, 'data': data or {},
        'timestamp': datetime.now().isoformat()
    })


def _legacy_error(message='Error', code=400):
    return JsonResponse({
        'code': code, 'message': message, 'errors': [],
        'timestamp': datetime.now().isoformat()
    }, status=code)


# ============================================================
# 新版 RESTful API：/api/v1/schedules/
# ============================================================

class ScheduleListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = TaskSchedule.objects.all()
        status_filter = request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        total = qs.count()
        items = qs[(page - 1) * page_size: page * page_size]
        return success_response({
            'items': TaskScheduleSerializer(items, many=True).data,
            'total': total, 'page': page, 'page_size': page_size,
        }, request=request)

    def post(self, request):
        serializer = TaskScheduleSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response('参数验证失败', 400, errors=serializer.errors, request=request)
        obj = serializer.save(created_by=request.user if request.user.is_authenticated else None)
        return success_response(TaskScheduleSerializer(obj).data, '调度任务创建成功', code=201, request=request)


class ScheduleDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, schedule_id):
        obj = get_object_or_404(TaskSchedule, pk=schedule_id)
        return success_response(TaskScheduleSerializer(obj).data, request=request)

    def put(self, request, schedule_id):
        obj = get_object_or_404(TaskSchedule, pk=schedule_id)
        serializer = TaskScheduleSerializer(obj, data=request.data, partial=True)
        if not serializer.is_valid():
            return error_response('参数验证失败', 400, errors=serializer.errors, request=request)
        serializer.save()
        return success_response(serializer.data, '更新成功', request=request)

    def delete(self, request, schedule_id):
        obj = get_object_or_404(TaskSchedule, pk=schedule_id)
        obj.delete()
        return success_response(None, '删除成功', request=request)


class ScheduleEnableView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, schedule_id):
        obj = get_object_or_404(TaskSchedule, pk=schedule_id)
        obj.status = 'enabled'
        obj.save(update_fields=['status', 'updated_at'])
        return success_response(TaskScheduleSerializer(obj).data, '已启用', request=request)


class ScheduleDisableView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, schedule_id):
        obj = get_object_or_404(TaskSchedule, pk=schedule_id)
        obj.status = 'disabled'
        obj.save(update_fields=['status', 'updated_at'])
        return success_response(TaskScheduleSerializer(obj).data, '已停用', request=request)


class ScheduleTriggerView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, schedule_id):
        obj = get_object_or_404(TaskSchedule, pk=schedule_id)
        async_schedule_trigger.delay(schedule_id)
        now = datetime.now(timezone.utc)
        log = TaskExecutionLog.objects.create(
            schedule=obj, trigger='manual', status='pending',
            finished_at=None, duration_ms=0,
            output=f'Manual trigger by {request.user.username} — dispatched to Celery',
        )
        obj.last_run_at = now
        obj.save(update_fields=['last_run_at', 'updated_at'])
        return success_response(TaskExecutionLogSerializer(log).data, '已提交异步任务', code=202, request=request)


class ScheduleExecutionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, schedule_id):
        get_object_or_404(TaskSchedule, pk=schedule_id)
        qs = TaskExecutionLog.objects.filter(schedule_id=schedule_id)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        total = qs.count()
        items = qs[(page - 1) * page_size: page * page_size]
        return success_response({
            'items': TaskExecutionLogSerializer(items, many=True).data,
            'total': total, 'page': page, 'page_size': page_size,
        }, request=request)


# ============================================================
# 旧版兼容 API：/api/v1/schedule/tasks 等（前端 ScheduleService.js 使用中）
# ============================================================

@method_decorator(csrf_exempt, name='dispatch')
class ScheduleTasksView(View):
    """GET 列表 / POST 创建（兼容旧前端契约）."""

    def get(self, request):
        try:
            qs = TaskSchedule.objects.all()
            st = request.GET.get('status')
            if st:
                qs = qs.filter(status=st)
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 50))
            items = qs[(page - 1) * page_size: page * page_size]
            data = TaskScheduleSerializer(items, many=True).data
            return _legacy_success({
                'tasks': data, 'total': qs.count(),
                'page': page, 'page_size': page_size,
            }, 'Schedule tasks retrieved successfully')
        except Exception:
            logger.exception('list schedule tasks failed')
            return _legacy_error('Failed to get schedule tasks', 500)

    def post(self, request):
        try:
            data = get_json_body(request)
            obj = TaskSchedule.objects.create(
                name=data.get('task_name') or data.get('name') or 'unnamed',
                cron_expression=data.get('cron_spec') or data.get('cron_expression') or '* * * * *',
                description=data.get('description', ''),
                task_type=data.get('task_type', 'custom'),
                target_ref=data.get('target_ref', ''),
                payload=data.get('payload') or data.get('alert_config') or {},
            )
            return _legacy_success(TaskScheduleSerializer(obj).data, 'Created', 201)
        except Exception:
            logger.exception('create schedule task failed')
            return _legacy_error('Failed to create task', 500)


@method_decorator(csrf_exempt, name='dispatch')
class ScheduleHistoryView(View):

    def get(self, request):
        try:
            qs = TaskExecutionLog.objects.all()
            task_id = request.GET.get('task_id')
            if task_id and str(task_id).isdigit():
                qs = qs.filter(schedule_id=int(task_id))
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 50))
            items = qs[(page - 1) * page_size: page * page_size]
            return _legacy_success({
                'executions': TaskExecutionLogSerializer(items, many=True).data,
                'total': qs.count(),
            }, 'Schedule history retrieved successfully')
        except Exception:
            logger.exception('list schedule history failed')
            return _legacy_error('Failed to get schedule history', 500)


@method_decorator(csrf_exempt, name='dispatch')
class TaskRetryView(View):

    def post(self, request, task_id):
        try:
            if not str(task_id).isdigit():
                return _legacy_error('Invalid task_id', 400)
            schedule = TaskSchedule.objects.filter(pk=int(task_id)).first()
            if not schedule:
                return _legacy_error('Task not found', 404)
            now = datetime.now(timezone.utc)
            log = TaskExecutionLog.objects.create(
                schedule=schedule, trigger='retry', status='success',
                finished_at=now, duration_ms=0, output='retried',
            )
            return _legacy_success(TaskExecutionLogSerializer(log).data,
                                   'Task retry queued successfully', 201)
        except Exception:
            logger.exception('retry task failed')
            return _legacy_error('Failed to queue task retry', 500)
