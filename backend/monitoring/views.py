# -*- coding: utf-8 -*-
"""Monitoring — 基于真实系统状态（DB / cache / schedule / notification）。

不引入随机指标；psutil 未安装时 system_metrics 返回 unavailable=true。
"""
import logging
import os
import time
from datetime import datetime, timezone, timedelta

from django.conf import settings
from django.core.cache import cache
from django.db import connection
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from common.response import success_response, error_response, get_json_body
from data.models import DataSource
from sync.models import SyncTask
from etl.models import ETLFlowRun
from audit.models import AuditLog
from notification.models import NotificationRecord
from schedule.models import TaskExecutionLog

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


def _db_check():
    t0 = time.monotonic()
    try:
        with connection.cursor() as c:
            c.execute('SELECT 1')
            c.fetchone()
        return {'status': 'ok', 'latency_ms': round((time.monotonic() - t0) * 1000, 2),
                'engine': connection.settings_dict.get('ENGINE', '')}
    except Exception as e:
        logger.exception('db check failed')
        return {'status': 'error', 'error': str(e)[:200]}


def _cache_check():
    t0 = time.monotonic()
    try:
        key = '_monitor_probe'
        cache.set(key, 'pong', 5)
        v = cache.get(key)
        return {'status': 'ok' if v == 'pong' else 'mismatch',
                'latency_ms': round((time.monotonic() - t0) * 1000, 2),
                'backend': settings.CACHES['default']['BACKEND']}
    except Exception as e:
        logger.exception('cache check failed')
        return {'status': 'error', 'error': str(e)[:200]}


def _system_metrics():
    try:
        import psutil  # type: ignore
    except ImportError:
        return {'unavailable': True, 'reason': 'psutil not installed'}
    try:
        vm = psutil.virtual_memory()
        du = psutil.disk_usage(os.path.abspath(os.sep))
        return {
            'unavailable': False,
            'cpu_percent': psutil.cpu_percent(interval=0.1),
            'memory_percent': vm.percent,
            'memory_total_mb': round(vm.total / 1024 / 1024),
            'disk_percent': du.percent,
            'disk_free_gb': round(du.free / 1024 / 1024 / 1024, 2),
        }
    except Exception as e:
        return {'unavailable': True, 'reason': str(e)[:200]}


# ============================================================
# 新版 RESTful：/api/v1/monitoring/...
# ============================================================

class HealthView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        db = _db_check()
        ch = _cache_check()
        overall = 'ok' if db['status'] == 'ok' and ch['status'] in ('ok', 'mismatch') else 'degraded'
        return success_response({
            'status': overall,
            'database': db,
            'cache': ch,
            'time': datetime.now(timezone.utc).isoformat(),
        }, request=request)


class SystemMetricsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return success_response(_system_metrics(), request=request)


class ApiMetricsView(APIView):
    """读 AuditLog 表近 N 小时的请求统计（middleware 会写入）。"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            hours = int(request.query_params.get('hours', 24))
        except (TypeError, ValueError):
            hours = 24
        hours = max(1, min(hours, 24 * 30))
        since = datetime.now(timezone.utc) - timedelta(hours=hours)
        qs = AuditLog.objects.filter(created_at__gte=since)
        total = qs.count()
        success = qs.filter(status='success').count()
        failed = qs.filter(status='failed').count()
        by_module = list(qs.values('module').annotate(
            count=__import__('django.db.models', fromlist=['Count']).Count('id')
        ).order_by('-count')[:20]) if total else []
        return success_response({
            'window_hours': hours,
            'total_requests': total,
            'success': success,
            'failed': failed,
            'by_module': by_module,
            'since': since.isoformat(),
        }, request=request)


class ScheduleStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = TaskExecutionLog.objects.all()
        recent = list(qs.order_by('-id')[:20].values(
            'id', 'schedule_id', 'trigger', 'status', 'started_at', 'finished_at',
        ))
        for r in recent:
            for k in ('started_at', 'finished_at'):
                if r.get(k):
                    r[k] = r[k].isoformat()
        return success_response({
            'total_executions': qs.count(),
            'success': qs.filter(status='success').count(),
            'failed': qs.filter(status='failed').count(),
            'running': qs.filter(status='running').count(),
            'recent': recent,
        }, request=request)


class NotificationStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = NotificationRecord.objects.all()
        recent = list(qs.order_by('-id')[:20].values(
            'id', 'channel_id', 'channel_type', 'status', 'sent_at', 'created_at',
        ))
        for r in recent:
            for k in ('sent_at', 'created_at'):
                if r.get(k):
                    r[k] = r[k].isoformat()
        return success_response({
            'total': qs.count(),
            'sent': qs.filter(status='sent').count(),
            'failed': qs.filter(status='failed').count(),
            'pending': qs.filter(status='pending').count(),
            'recent': recent,
        }, request=request)


# ============================================================
# 旧版兼容：用真实库数据
# ============================================================

@method_decorator(csrf_exempt, name='dispatch')
class SyncMonitorView(View):

    def get(self, request):
        try:
            tasks = list(SyncTask.objects.values(
                'id', 'name', 'status', 'last_run_at', 'next_run_at', 'updated_at'
            )[:50])
            for t in tasks:
                for k in ('last_run_at', 'next_run_at', 'updated_at'):
                    if t.get(k):
                        t[k] = t[k].isoformat()
            total = SyncTask.objects.count()
            metrics = {
                'total_tasks': total,
                'enabled': SyncTask.objects.filter(status='enabled').count(),
                'paused': SyncTask.objects.filter(status='paused').count(),
                'failed': SyncTask.objects.filter(status='failed').count(),
                'running': SyncTask.objects.filter(status='running').count(),
            }
            return _legacy_success({
                'tasks': tasks, 'metrics': metrics,
            }, 'Sync monitor data retrieved successfully')
        except Exception:
            logger.exception('sync monitor failed')
            return _legacy_error('Failed to get sync monitor data', 500)


@method_decorator(csrf_exempt, name='dispatch')
class HealthCheckSourcesView(View):

    def get(self, request):
        try:
            sources = []
            for ds in DataSource.objects.all()[:200]:
                sources.append({
                    'source_id': ds.id, 'name': ds.name, 'type': ds.type,
                    'host': ds.host, 'status': ds.status,
                    'last_checked': ds.updated_at.isoformat() if ds.updated_at else None,
                })
            return _legacy_success({
                'sources': sources, 'total_checked': len(sources),
                'checked_at': datetime.now().isoformat(),
            }, 'Health check completed')
        except Exception:
            logger.exception('health check sources failed')
            return _legacy_error('Health check failed', 500)


@method_decorator(csrf_exempt, name='dispatch')
class HealthCheckConfigView(View):
    """返回静态、可解释的检查配置（不再生成假告警渠道）。"""

    def get(self, request):
        config = {
            'enabled': True,
            'check_interval_sec': int(os.getenv('HEALTHCHECK_INTERVAL', '60')),
            'timeout_sec': int(os.getenv('HEALTHCHECK_TIMEOUT', '30')),
            'retry_count': int(os.getenv('HEALTHCHECK_RETRY', '3')),
            'cache_backend': settings.CACHES['default']['BACKEND'],
            'db_engine': connection.settings_dict.get('ENGINE', ''),
        }
        return _legacy_success({'config': config}, 'Health check config retrieved successfully')

    def put(self, request):
        try:
            data = get_json_body(request)
            return _legacy_success({
                'config': data,
                'persisted': False,
                'note': 'V1.0: config change accepted but not persisted; use env vars instead.',
            }, 'Acknowledged')
        except Exception:
            logger.exception('healthcheck config put failed')
            return _legacy_error('Failed to update', 500)


@method_decorator(csrf_exempt, name='dispatch')
class SystemHeartbeatView(View):

    def get(self, request):
        try:
            db = _db_check()
            ch = _cache_check()
            metrics = _system_metrics()
            return _legacy_success({
                'status': 'healthy' if db['status'] == 'ok' else 'degraded',
                'timestamp': datetime.now().isoformat(),
                'database': db, 'cache': ch, 'metrics': metrics,
            }, 'Heartbeat check successful')
        except Exception:
            logger.exception('heartbeat failed')
            return _legacy_error('Heartbeat check failed', 500)


@method_decorator(csrf_exempt, name='dispatch')
class SystemLogsView(View):
    """读 backend/logs/app.log 末尾 N 行（不暴露 trace stack 等敏感信息）。"""

    def get(self, request):
        try:
            level = request.GET.get('level', '').upper()
            try:
                limit = int(request.GET.get('page_size', 100))
            except (TypeError, ValueError):
                limit = 100
            limit = max(1, min(limit, 500))

            log_path = settings.LOG_DIR / 'app.log'
            lines = []
            if log_path.exists():
                with open(log_path, 'r', encoding='utf-8', errors='replace') as f:
                    try:
                        f.seek(0, 2)
                        size = f.tell()
                        f.seek(max(0, size - 200 * 1024))  # 末尾 200KB
                        tail = f.read().splitlines()
                    except Exception:
                        f.seek(0)
                        tail = f.read().splitlines()
                tail = tail[-limit:]
                for i, ln in enumerate(tail):
                    if level and f'| {level:<8}' not in ln:
                        continue
                    lines.append({'idx': i, 'line': ln})
            return _legacy_success({
                'logs': lines, 'total': len(lines),
                'level': level or 'ALL',
                'source': str(log_path),
            }, 'System logs retrieved successfully')
        except Exception:
            logger.exception('system logs failed')
            return _legacy_error('Failed to get system logs', 500)


@method_decorator(csrf_exempt, name='dispatch')
class LogArchiveView(View):
    """列出 backend/logs/ 下的滚动日志文件（不读内容）。"""

    def get(self, request):
        try:
            files = []
            log_dir = settings.LOG_DIR
            if log_dir.exists():
                for p in sorted(log_dir.glob('*.log*')):
                    try:
                        st = p.stat()
                        files.append({
                            'name': p.name,
                            'size_bytes': st.st_size,
                            'modified_at': datetime.fromtimestamp(st.st_mtime).isoformat(),
                        })
                    except OSError:
                        continue
            return _legacy_success({'archives': files, 'total': len(files)},
                                   'Log archives retrieved successfully')
        except Exception:
            logger.exception('log archive failed')
            return _legacy_error('Failed to get log archives', 500)
