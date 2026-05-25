"""ETL Flow CRUD + Validate API Views"""
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Q

from .models import ETLFlow
from common.response import success_response, error_response, get_json_body
from permissions.decorators import has_permission


# ==================== List + Create ====================

@method_decorator(csrf_exempt, name='dispatch')
class ETLFlowListView(View):
    """GET 列表 + POST 新建"""

    def get(self, request):
        """GET /api/v1/etl-flows/"""
        try:
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            search = request.GET.get('search', '').strip()
            status = request.GET.get('status', '').strip()

            qs = ETLFlow.objects.all()
            if search:
                qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search))
            if status:
                qs = qs.filter(status=status)

            total = qs.count()
            offset = (page - 1) * page_size
            items = [f.to_dict(include_canvas=False) for f in qs[offset:offset + page_size]]

            return success_response({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)

    def post(self, request):
        """POST /api/v1/etl-flows/"""
        if not has_permission(request, 'etl:create'):
            return error_response('权限不足，需要 etl:create', 403)
        try:
            data = get_json_body(request)
            name = (data.get('name') or '').strip()

            if not name:
                return error_response('流程名称不能为空', 400, [{'field': 'name', 'message': '必填'}])

            flow = ETLFlow.objects.create(
                name=name,
                description=data.get('description', ''),
                canvas_json=data.get('canvas_json') or {'nodes': [], 'edges': []},
                status='draft',
            )
            return success_response(flow.to_dict(include_canvas=True), '创建成功', 201)
        except Exception as e:
            return error_response(f'创建失败: {str(e)}', 500)


# ==================== Detail + Update + Delete ====================

@method_decorator(csrf_exempt, name='dispatch')
class ETLFlowDetailView(View):
    """GET 详情 + PUT 编辑 + DELETE 删除"""

    def get(self, request, flow_id):
        """GET /api/v1/etl-flows/{id}/"""
        try:
            flow = ETLFlow.objects.get(id=flow_id)
            return success_response(flow.to_dict(include_canvas=True))
        except ETLFlow.DoesNotExist:
            return error_response('流程不存在', 404)
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)

    def put(self, request, flow_id):
        """PUT /api/v1/etl-flows/{id}/"""
        try:
            flow = ETLFlow.objects.get(id=flow_id)
            data = get_json_body(request)

            if 'name' in data and data['name'] is not None:
                flow.name = data['name'].strip()
            if 'description' in data and data['description'] is not None:
                flow.description = data['description']
            if 'canvas_json' in data and data['canvas_json'] is not None:
                flow.canvas_json = data['canvas_json']
            if 'status' in data and data['status']:
                flow.status = data['status']

            flow.save()
            flow.refresh_from_db()
            return success_response(flow.to_dict(include_canvas=True), '更新成功')
        except ETLFlow.DoesNotExist:
            return error_response('流程不存在', 404)
        except Exception as e:
            return error_response(f'更新失败: {str(e)}', 500)

    def delete(self, request, flow_id):
        """DELETE /api/v1/etl-flows/{id}/"""
        if not has_permission(request, 'etl:delete'):
            return error_response('权限不足，需要 etl:delete', 403)
        try:
            flow = ETLFlow.objects.get(id=flow_id)
            flow.delete()
            return success_response(None, '删除成功')
        except ETLFlow.DoesNotExist:
            return error_response('流程不存在', 404)
        except Exception as e:
            return error_response(f'删除失败: {str(e)}', 500)


# ==================== Validate ====================

@method_decorator(csrf_exempt, name='dispatch')
class ETLFlowValidateView(View):
    """POST /api/v1/etl-flows/{id}/validate/ — 画布结构校验"""

    def post(self, request, flow_id):
        try:
            flow = ETLFlow.objects.get(id=flow_id)
            canvas = flow.canvas_json or {}
            nodes = canvas.get('nodes', [])
            edges = canvas.get('edges', [])

            issues = []

            # 1. nodes 不能为空
            if not nodes:
                issues.append({'type': 'empty', 'message': '画布上没有节点，请至少添加 Source 和 Sink'})
                return success_response({
                    'valid': False, 'node_count': 0, 'edge_count': len(edges), 'issues': issues
                })

            # 2. node id 不能重复
            node_ids = [n.get('id') for n in nodes]
            if len(node_ids) != len(set(node_ids)):
                issues.append({'type': 'duplicate_id', 'message': '存在重复的节点 ID'})

            node_id_set = set(node_ids)

            # 3. 至少需要 Source + Sink
            has_source = any(n.get('type') == 'source' for n in nodes)
            has_sink = any(n.get('type') == 'sink' for n in nodes)
            if not has_source or not has_sink:
                issues.append({'type': 'missing_required', 'message': '流程至少需要一个 Source 节点和一个 Sink 节点'})

            # 4. edge source/target 必须存在，且 source !== target
            for e in edges:
                src = e.get('source')
                tgt = e.get('target')
                if src not in node_id_set:
                    issues.append({'type': 'invalid_edge', 'edge_id': e.get('id'), 'message': f'连线 source 节点 "{src}" 不存在'})
                if tgt not in node_id_set:
                    issues.append({'type': 'invalid_edge', 'edge_id': e.get('id'), 'message': f'连线 target 节点 "{tgt}" 不存在'})
                if src and tgt and src == tgt:
                    issues.append({'type': 'self_loop', 'edge_id': e.get('id'), 'message': '不允许节点连接自身'})

            valid = len(issues) == 0
            return success_response({
                'valid': valid,
                'node_count': len(nodes),
                'edge_count': len(edges),
                'issues': issues,
            })
        except ETLFlow.DoesNotExist:
            return error_response('流程不存在', 404)
        except Exception as e:
            return error_response(f'校验失败: {str(e)}', 500)
