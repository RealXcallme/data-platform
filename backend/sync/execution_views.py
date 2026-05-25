"""Execution Monitor API — 基于 SyncTaskRun 的运行记录查询/统计/趋势"""
from datetime import datetime, timedelta, timezone

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Q, Count, Avg, Sum
from django.db.models.functions import TruncDate

from .models import SyncTaskRun
from common.response import success, fail


def run_to_dict(run):
    return {
        'id': run.id,
        'task_id': run.task_id,
        'task_name': run.task.name,
        'datasource_name': run.task.datasource.name,
        'status': run.status,
        'trigger_type': 'manual',
        'started_at': run.started_at.isoformat() if run.started_at else None,
        'finished_at': run.finished_at.isoformat() if run.finished_at else None,
        'duration_seconds': run.duration_seconds,
        'rows_synced': run.rows_synced,
        'error_message': run.error_message,
    }


# ==================== List ====================

@method_decorator(csrf_exempt, name='dispatch')
class ExecutionListView(View):
    """GET /api/v1/executions/ — 运行记录列表"""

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

@method_decorator(csrf_exempt, name='dispatch')
class ExecutionStatsView(View):
    """GET /api/v1/executions/stats/ — 统计概览"""

    def get(self, request):
        try:
            today = datetime.now(timezone.utc).date()
            qs_today = SyncTaskRun.objects.filter(started_at__date=today)

            today_total = qs_today.count()
            today_success = qs_today.filter(status='success').count()
            today_failed = qs_today.filter(status='failed').count()
            success_rate = round(today_success / today_total * 100, 2) if today_total > 0 else 0

            agg = qs_today.aggregate(avg_dur=Avg('duration_seconds'), total_rows=Sum('rows_synced'))
            avg_duration = round(agg['avg_dur'], 1) if agg['avg_dur'] else 0
            total_rows = agg['total_rows'] or 0

            recent_success = [
                run_to_dict(r) for r in
                SyncTaskRun.objects.select_related('task__datasource')
                .filter(status='success').order_by('-started_at')[:5]
            ]
            recent_failures = [
                run_to_dict(r) for r in
                SyncTaskRun.objects.select_related('task__datasource')
                .filter(status='failed').order_by('-started_at')[:5]
            ]

            return success({
                'today_total': today_total,
                'today_success': today_success,
                'today_failed': today_failed,
                'success_rate': success_rate,
                'avg_duration_seconds': avg_duration,
                'total_rows_synced': total_rows,
                'recent_runs': recent_success,
                'recent_failures': recent_failures,
            })
        except Exception as e:
            return fail(f'统计失败: {str(e)}', 500)


# ==================== Trends ====================

@method_decorator(csrf_exempt, name='dispatch')
class ExecutionTrendsView(View):
    """GET /api/v1/executions/trends/?days=7 — 趋势数据"""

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

            by_date = {r['date'].isoformat(): r for r in runs}

            items = []
            cursor = start_date
            while cursor <= end_date:
                key = cursor.isoformat()
                row = by_date.get(key, {})
                items.append({
                    'date': key,
                    'total': row.get('total', 0),
                    'success': row.get('success', 0),
                    'failed': row.get('failed', 0),
                })
                cursor += timedelta(days=1)

            return success({'items': items, 'days': days})
        except Exception as e:
            return fail(f'趋势查询失败: {str(e)}', 500)
