"""Workspace CRUD API Views"""
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Q

from .models import Workspace, WorkspaceMember
from common.response import success_response, error_response, get_json_body
from permissions.decorators import has_permission


@method_decorator(csrf_exempt, name='dispatch')
class WorkspaceListView(View):
    def get(self, request):
        try:
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            search = request.GET.get('search', '').strip()

            qs = Workspace.objects.all()
            if search:
                qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search))

            total = qs.count()
            offset = (page - 1) * page_size
            items = [w.to_dict(include_counts=True) for w in qs[offset:offset + page_size]]

            return success_response({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)

    def post(self, request):
        if not has_permission(request, 'workspace:create'):
            return error_response('权限不足，需要 workspace:create', 403)
        try:
            data = get_json_body(request)
            name = (data.get('name') or '').strip()
            if not name:
                return error_response('空间名称不能为空', 400, [{'field': 'name', 'message': '必填'}])

            ws = Workspace.objects.create(
                name=name,
                description=data.get('description', ''),
                created_by=data.get('created_by', 'admin'),
            )
            WorkspaceMember.objects.create(workspace=ws, username=ws.created_by, role='owner')
            return success_response(ws.to_dict(include_counts=True), '创建成功', 201)
        except Exception as e:
            return error_response(f'创建失败: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class WorkspaceDetailView(View):
    def get(self, request, ws_id):
        try:
            ws = Workspace.objects.get(id=ws_id)
            return success_response(ws.to_dict(include_counts=True))
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)

    def put(self, request, ws_id):
        if not has_permission(request, 'workspace:update'):
            return error_response('权限不足，需要 workspace:update', 403)
        try:
            ws = Workspace.objects.get(id=ws_id)
            data = get_json_body(request)
            if 'name' in data and data['name'] is not None:
                ws.name = data['name'].strip()
            if 'description' in data:
                ws.description = data['description']
            if 'status' in data and data['status']:
                ws.status = data['status']
            ws.save()
            return success_response(ws.to_dict(include_counts=True), '更新成功')
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)
        except Exception as e:
            return error_response(f'更新失败: {str(e)}', 500)

    def delete(self, request, ws_id):
        if not has_permission(request, 'workspace:delete'):
            return error_response('权限不足，需要 workspace:delete', 403)
        try:
            ws = Workspace.objects.get(id=ws_id)
            ws.delete()
            return success_response(None, '删除成功')
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)
        except Exception as e:
            return error_response(f'删除失败: {str(e)}', 500)
