"""Execution Monitor API — 基于 SyncTaskRun 的运行记录查询/统计/趋势"""
from datetime import datetime, timedelta, timezone

from django.views import View
from django.db.models import Q, Count, Avg, Sum
from django.db.models.functions import TruncDate

from common.mixins import PermissionMixin
from .models import SyncTaskRun
from common.response import success, fail


def run_to_dict(r):
    return {
        'id': r.id,
        'task_id': r.task_id,
        'task_name': r.task.name,
        'datasource_name': r.task.datasource.name,
        'status': r.status,
        'trigger_type': 'manual',
        'started_at': r.started_at.isoformat() if r.started_at else None,
        'finished_at': r.finished_at.isoformat() if r.finished_at else None,
        'duration_seconds': r.duration_seconds,
        'rows_synced': r.rows_synced,
        'error_message': r.error_message,
    }


# ==================== List ====================

class ExecutionListView(PermissionMixin, View):
    """GET /api/v1/executions/ — 执行记录列表（分页+筛选）"""
    permission_required = 'execution:view'

    def get(self, request):
        try:
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            search = request.GET.get('search', '').strip()
            status = request.GET.get('status', '').strip()
            task_id = request.GET.get('task_id', '').strip()
            start_date = request.GET.get('start_date', '').strip()
            end_date = request.GET.get('end_date', '').strip()

            qs = SyncTaskRun.objects.select_related('task__datasource').all()

            if search:
                qs = qs.filter(
                    Q(task__name__icontains=search) |
                    Q(task__datasource__name__icontains=search)
                )
            if status:
                qs = qs.filter(status=status)
            if task_id:
                qs = qs.filter(task_id=int(task_id))
            if start_date:
                qs = qs.filter(started_at__date__gte=start_date)
            if end_date:
                qs = qs.filter(started_at__date__lte=end_date)

            total = qs.count()
            offset = (page - 1) * page_size
            items = [run_to_dict(r) for r in qs[offset:offset + page_size]]

            return success({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except Exception as e:
            return fail(f'查询失败: {str(e)}', 500)


# ==================== Stats ====================

class ExecutionStatsView(PermissionMixin, View):
    """GET /api/v1/executions/stats/ — 统计概览"""
    permission_required = 'execution:view'

    def get(self, request):
        try:
            today = datetime.now(timezone.utc).date()
            runs_today = SyncTaskRun.objects.filter(started_at__date=today)

            today_total = runs_today.count()
            today_success = runs_today.filter(status='success').count()
            today_failed = runs_today.filter(status='failed').count()
            success_rate = round(today_success / today_total * 100, 1) if today_total > 0 else 0
            avg_duration = runs_today.aggregate(avg=Avg('duration_seconds'))['avg'] or 0
            total_rows = runs_today.aggregate(s=Sum('rows_synced'))['s'] or 0

            recent_success = list(
                SyncTaskRun.objects.filter(status='success')
                .select_related('task__datasource')
                .order_by('-finished_at')[:5]
                .values('id', 'task__name', 'finished_at', 'duration_seconds', 'rows_synced')
            )
            recent_failures = list(
                SyncTaskRun.objects.filter(status='failed')
                .select_related('task__datasource')
                .order_by('-finished_at')[:5]
                .values('id', 'task__name', 'finished_at', 'error_message')
            )

            return success({
                'today_total': today_total,
                'today_success': today_success,
                'today_failed': today_failed,
                'success_rate': success_rate,
                'avg_duration_seconds': round(avg_duration, 2),
                'total_rows_synced': total_rows,
                'recent_runs': recent_success,
                'recent_failures': recent_failures,
            })
        except Exception as e:
            return fail(f'统计失败: {str(e)}', 500)


# ==================== Trends ====================

class ExecutionTrendsView(PermissionMixin, View):
    """GET /api/v1/executions/trends/ — 趋势图数据"""
    permission_required = 'execution:view'

    def get(self, request):
        try:
            days = int(request.GET.get('days', 7))
            end_date = datetime.now(timezone.utc).date()
            start_date = end_date - timedelta(days=days - 1)

            runs = (
                SyncTaskRun.objects
                .filter(started_at__date__gte=start_date, started_at__date__lte=end_date)
                .annotate(date=TruncDate('started_at'))
                .values('date')
                .annotate(
                    total=Count('id'),
                    success=Count('id', filter=Q(status='success')),
                    failed=Count('id', filter=Q(status='failed')),
                )
                .order_by('date')
            )

            date_map = {r['date']: r for r in runs}
            items = []
            cursor = start_date
            while cursor <= end_date:
                r = date_map.get(cursor, {'total': 0, 'success': 0, 'failed': 0})
                items.append({
                    'date': cursor.isoformat(),
                    'total': r['total'],
                    'success': r['success'],
                    'failed': r['failed'],
                })
                cursor += timedelta(days=1)

            return success({'items': items, 'days': days})
        except Exception as e:
            return fail(f'趋势查询失败: {str(e)}', 500)
