# -*- coding: utf-8 -*-
"""Main module legacy endpoints — V1.0 returns 501 for unimplemented features.

These endpoints used to return hard-coded sample data (exec001/rollback001/etc.).
Real execution tracking lives in /api/v1/execution/, /api/v1/etl-flows/<id>/runs/,
and /api/v1/schedules/<id>/executions/. Hierarchy and rollback features are out of V1.0 scope.
"""
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from datetime import datetime


def _not_implemented(feature, hint=''):
    body = {
        'code': 501,
        'message': f'{feature} 在 V1.0 中未实现',
        'data': {},
        'feature': feature,
        'hint': hint,
        'timestamp': datetime.now().isoformat(),
    }
    return JsonResponse(body, status=501)


@method_decorator(csrf_exempt, name='dispatch')
class ExecutionTasksView(View):
    """Deprecated — use /api/v1/execution/ or /api/v1/etl-flows/<id>/runs/."""
    def get(self, request):
        return _not_implemented(
            'main.ExecutionTasks',
            hint='请使用 /api/v1/execution/tasks 或 /api/v1/etl-flows/<id>/runs/',
        )


@method_decorator(csrf_exempt, name='dispatch')
class HierarchyDimensionView(View):
    """Out of V1.0 scope (维度层级 OLAP)."""
    def get(self, request, dimension_id):
        return _not_implemented('维度层级 (Hierarchy Dimension)')


@method_decorator(csrf_exempt, name='dispatch')
class RollbackLogsView(View):
    """Out of V1.0 scope (报表/数据集回滚)."""
    def get(self, request):
        return _not_implemented(
            '回滚日志 (Rollback Logs)',
            hint='报告版本回滚为 V1.x 计划功能',
        )

