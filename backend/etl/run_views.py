"""ETL Runtime API Views"""
import copy
from datetime import datetime, timezone

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import ETLFlow, ETLFlowRun
from .runtime_engine import topological_sort
from .runtime_dispatcher import dispatch
from common.response import success_response, error_response
from permissions.decorators import has_permission

from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes


# ==================== Run (Execute) ====================

@method_decorator(csrf_exempt, name='dispatch')
class ETLFlowRunView(View):
    """ETL 流程执行"""

    @extend_schema(
        tags=['ETL Runtime'],
        summary='执行 ETL 流程',
        description='对指定流程执行一次运行。当前阶段为同步执行，未来将支持异步调度。',
        parameters=[
            OpenApiParameter(name='id', type=OpenApiTypes.INT, location=OpenApiParameter.PATH, description='流程 ID'),
        ],
        request=None,
        responses={
            200: OpenApiTypes.OBJECT,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
        examples=[
            OpenApiExample('成功响应', value={
                'code': 200, 'message': '执行完成',
                'data': {'id': 1, 'flow_id': 2, 'status': 'success', 'trigger_mode': 'manual', 'total_nodes': 3}
            })
        ]
    )

    def post(self, request, flow_id):
        if not has_permission(request, 'etl:run'):
            return error_response('权限不足，需要 etl:run', 403)
        try:
            flow = ETLFlow.objects.get(id=flow_id)
            canvas = flow.canvas_json or {}
            nodes = canvas.get('nodes', [])
            edges = canvas.get('edges', [])

            if not nodes:
                return error_response('画布上没有节点，无法执行', 400)

            # 拓扑排序校验环路
            from .runtime_engine import topological_sort
            ordered = topological_sort(copy.deepcopy(nodes), edges)
            if len(ordered) != len(nodes):
                return error_response('画布存在环路，无法执行', 400)

            # 创建 Run（pending）+ 快照
            run = ETLFlowRun.objects.create(
                flow=flow,
                snapshot_json={'nodes': copy.deepcopy(nodes), 'edges': copy.deepcopy(edges)},
                status='pending',
                trigger_mode='manual',
                total_nodes=len(nodes),
            )

            # 调度执行（当前同步，后续可接 Celery）
            dispatch(run.id)

            run.refresh_from_db()
            return success_response(run.to_dict(include_nodes=True), '执行完成')
        except ETLFlow.DoesNotExist:
            return error_response('流程不存在', 404)
        except Exception as e:
            return error_response(f'执行失败: {str(e)}', 500)


# ==================== Run List ====================

@method_decorator(csrf_exempt, name='dispatch')
class ETLFlowRunListView(View):
    """GET /api/v1/etl-flows/{id}/runs/ — 运行历史"""

    def get(self, request, flow_id):
        try:
            flow = ETLFlow.objects.get(id=flow_id)
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))

            qs = ETLFlowRun.objects.filter(flow=flow).order_by('-created_at')
            total = qs.count()
            offset = (page - 1) * page_size
            items = [r.to_dict(include_nodes=False) for r in qs[offset:offset + page_size]]

            return success_response({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except ETLFlow.DoesNotExist:
            return error_response('流程不存在', 404)
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)


# ==================== Run Detail ====================

@method_decorator(csrf_exempt, name='dispatch')
class ETLRunDetailView(View):
    """GET /api/v1/etl-runs/{run_id}/ — 运行详情（含 node_runs）"""

    def get(self, request, run_id):
        try:
            run = ETLFlowRun.objects.prefetch_related('node_runs').get(id=run_id)
            return success_response(run.to_dict(include_nodes=True))
        except ETLFlowRun.DoesNotExist:
            return error_response('运行记录不存在', 404)
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)


# ==================== Graph State ====================

@method_decorator(csrf_exempt, name='dispatch')
class ETLRunGraphView(View):
    """GET /api/v1/etl-runs/{run_id}/graph/ — 带 run_status 的 canvas"""

    def get(self, request, run_id):
        try:
            run = ETLFlowRun.objects.prefetch_related('node_runs').get(id=run_id)
            canvas = run.snapshot_json or {}
            nodes = canvas.get('nodes', [])
            edges = canvas.get('edges', [])

            # node_id → run_status
            status_map = {nr.node_id: nr.status for nr in run.node_runs.all()}

            nodes_with_status = []
            for n in nodes:
                n_copy = copy.deepcopy(n)
                n_copy['run_status'] = status_map.get(n['id'], 'pending')
                nodes_with_status.append(n_copy)

            return success_response({
                'run_id': run.id,
                'status': run.status,
                'nodes': nodes_with_status,
                'edges': copy.deepcopy(edges),
            })
        except ETLFlowRun.DoesNotExist:
            return error_response('运行记录不存在', 404)
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)
