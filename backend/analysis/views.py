# -*- coding: utf-8 -*-
"""Analysis Module — 基于真实库表的统计与聚合，无随机数据。"""
import logging
from datetime import datetime, timedelta, timezone

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from common.response import success_response, error_response, get_json_body
from common.cache_helper import cache_view, invalidate_category
from common.cache_keys import execution_stats_key, execution_trends_key
from data.models import DataSource
from etl.models import ETLFlow, ETLFlowRun
from analytics.models import Dashboard
from sync.models import SyncTask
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


def _trend_by_day(qs, days=14):
    """按天聚合 created_at；返回 [{date, count}]，末尾为今天，缺失天补 0。"""
    end = datetime.now(timezone.utc).date()
    start = end - timedelta(days=days - 1)
    rows = (qs.filter(created_at__date__gte=start, created_at__date__lte=end)
              .annotate(d=TruncDate('created_at'))
              .values('d')
              .annotate(c=Count('id'))
              .order_by('d'))
    bucket = {r['d'].isoformat(): r['c'] for r in rows}
    out = []
    cur = start
    while cur <= end:
        out.append({'date': cur.isoformat(), 'count': bucket.get(cur.isoformat(), 0)})
        cur += timedelta(days=1)
    return out


# ============================================================
# 新版 RESTful：/api/v1/analysis/...
# ============================================================

class OverviewView(APIView):
    permission_classes = [IsAuthenticated]

    @cache_view(lambda self, req: execution_stats_key(), ttl='medium')
    def get(self, request):
        data = {
            'datasource_count': DataSource.objects.count(),
            'etl_flow_count': ETLFlow.objects.count(),
            'dashboard_count': Dashboard.objects.count(),
            'sync_task_count': SyncTask.objects.count(),
            'etl_run_total': ETLFlowRun.objects.count(),
            'etl_run_success': ETLFlowRun.objects.filter(status='success').count(),
            'etl_run_failed': ETLFlowRun.objects.filter(status='failed').count(),
        }
        return success_response(data, request=request)


class TrendsView(APIView):
    """按天聚合各资源创建数量，days 参数 1~90。"""
    permission_classes = [IsAuthenticated]

    @cache_view(lambda self, req: execution_trends_key(int(req.query_params.get('days', 14))), ttl='short')
    def get(self, request):
        try:
            days = int(request.query_params.get('days', 14))
        except (TypeError, ValueError):
            days = 14
        days = max(1, min(days, 90))
        return success_response({
            'days': days,
            'datasource': _trend_by_day(DataSource.objects.all(), days),
            'etl_flow':   _trend_by_day(ETLFlow.objects.all(), days),
            'dashboard':  _trend_by_day(Dashboard.objects.all(), days),
            'etl_run':    _trend_by_day(ETLFlowRun.objects.all(), days),
        }, request=request)


class RecentActivityView(APIView):
    """最近 N 条 ETL 运行 + 同步任务事件，由 created_at 排序。"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            limit = int(request.query_params.get('limit', 20))
        except (TypeError, ValueError):
            limit = 20
        limit = max(1, min(limit, 100))

        etl_runs = list(ETLFlowRun.objects.order_by('-id')[:limit].values(
            'id', 'flow_id', 'status', 'created_at'
        ))
        for r in etl_runs:
            r['type'] = 'etl_run'
            r['created_at'] = r['created_at'].isoformat() if r['created_at'] else None

        sync_tasks = list(SyncTask.objects.order_by('-updated_at')[:limit].values(
            'id', 'name', 'status', 'last_run_at', 'updated_at'
        ))
        for s in sync_tasks:
            s['type'] = 'sync_task'
            s['last_run_at'] = s['last_run_at'].isoformat() if s['last_run_at'] else None
            s['updated_at'] = s['updated_at'].isoformat() if s['updated_at'] else None

        return success_response({
            'etl_runs': etl_runs,
            'sync_tasks': sync_tasks,
        }, request=request)


# ============================================================
# 旧版兼容：返回基于真实数据的有意义内容
# ============================================================

@method_decorator(csrf_exempt, name='dispatch')
class LineageDataView(View):
    """根据 ETL flow 的 canvas_json 推导节点/边。"""

    def get(self, request):
        try:
            flow_id = request.GET.get('flow_id') or request.GET.get('table_name')
            nodes, edges = [], []
            flows = ETLFlow.objects.all()
            if flow_id and str(flow_id).isdigit():
                flows = flows.filter(pk=int(flow_id))
            for flow in flows[:20]:
                canvas = flow.canvas_json or {}
                for n in canvas.get('nodes', []):
                    nodes.append({
                        'id': f'{flow.id}:{n.get("id")}',
                        'name': n.get('label') or n.get('id'),
                        'type': n.get('type', 'node'),
                        'flow_id': flow.id,
                    })
                for e in canvas.get('edges', []):
                    edges.append({
                        'source': f'{flow.id}:{e.get("source")}',
                        'target': f'{flow.id}:{e.get("target")}',
                        'type': e.get('type', 'flow'),
                    })
            return _legacy_success({
                'flow_id': flow_id,
                'nodes': nodes, 'edges': edges,
                'total_nodes': len(nodes), 'total_edges': len(edges),
            }, 'Lineage data retrieved successfully')
        except Exception:
            logger.exception('lineage data failed')
            return _legacy_error('Failed to get lineage data', 500)


@method_decorator(csrf_exempt, name='dispatch')
class LineageMetadataScanView(View):
    """对已存在的 DataSource 列表做"扫描"——返回真实数据源摘要。"""

    def get(self, request):
        try:
            sources = list(DataSource.objects.values('id', 'name', 'type', 'status'))
            return _legacy_success({
                'scanned_count': len(sources),
                'datasources': sources,
                'scanned_at': datetime.now().isoformat(),
            }, 'Metadata scan completed')
        except Exception:
            logger.exception('metadata scan failed')
            return _legacy_error('Failed to scan metadata', 500)


@method_decorator(csrf_exempt, name='dispatch')
class PerformanceAnalysisView(View):
    """统计 ETL 运行平均耗时/成功率（基于 ETLFlowRun.created_at 与 status）。"""

    def post(self, request):
        try:
            data = get_json_body(request)
            flow_id = data.get('flow_id')
            qs = ETLFlowRun.objects.all()
            if flow_id and str(flow_id).isdigit():
                qs = qs.filter(flow_id=int(flow_id))
            total = qs.count()
            success = qs.filter(status='success').count()
            failed = qs.filter(status='failed').count()
            return _legacy_success({
                'flow_id': flow_id,
                'total_runs': total,
                'success_runs': success,
                'failed_runs': failed,
                'success_rate': round(success / total, 4) if total else 0,
            }, 'Performance analysis completed')
        except Exception:
            logger.exception('performance analysis failed')
            return _legacy_error('Performance analysis failed', 500)


@method_decorator(csrf_exempt, name='dispatch')
class QueryPlanView(View):
    """返回 ETLFlowRun 的快照节点序列作为"执行计划"。"""

    def get(self, request, query_id):
        try:
            if not str(query_id).isdigit():
                return _legacy_error('Invalid query_id', 400)
            run = ETLFlowRun.objects.filter(pk=int(query_id)).first()
            if not run:
                return _legacy_error('Not found', 404)
            snapshot = run.snapshot_json or {}
            plan = [{
                'step': i + 1,
                'node_id': n.get('id'),
                'type': n.get('type', 'node'),
                'label': n.get('label') or n.get('id'),
            } for i, n in enumerate(snapshot.get('nodes', []))]
            return _legacy_success({
                'query_id': query_id, 'plan': plan,
                'status': run.status, 'total_steps': len(plan),
            }, 'Query plan retrieved successfully')
        except Exception:
            logger.exception('query plan failed')
            return _legacy_error('Failed to get query plan', 500)


@method_decorator(csrf_exempt, name='dispatch')
class DashboardDataView(View):
    """返回 Dashboard + widgets 元信息，不构造假数据。"""

    def get(self, request):
        try:
            dashboard_id = request.GET.get('dashboard_id')
            qs = Dashboard.objects.all()
            if dashboard_id and str(dashboard_id).isdigit():
                qs = qs.filter(pk=int(dashboard_id))
            items = [d.to_dict(include_widgets=True) for d in qs[:50]]
            return _legacy_success({
                'dashboards': items, 'total': len(items),
                'last_updated': datetime.now().isoformat(),
            }, 'Dashboard data retrieved successfully')
        except Exception:
            logger.exception('dashboard data failed')
            return _legacy_error('Failed to get dashboard data', 500)


@method_decorator(csrf_exempt, name='dispatch')
class AuditLogsView(View):
    """读真实 AuditLog 表。"""

    def get(self, request):
        try:
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 50))
            qs = AuditLog.objects.all()
            module = request.GET.get('module')
            if module:
                qs = qs.filter(module=module)
            total = qs.count()
            items = [a.to_dict() for a in qs[(page - 1) * page_size: page * page_size]]
            return _legacy_success({
                'logs': items, 'total': total,
                'page': page, 'page_size': page_size,
            }, 'Audit logs retrieved successfully')
        except Exception:
            logger.exception('audit logs failed')
            return _legacy_error('Failed to get audit logs', 500)
