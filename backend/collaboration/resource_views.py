"""Shared Resource API Views"""
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import Workspace, SharedResource
from common.response import success_response, error_response, get_json_body
from permissions.decorators import has_permission

VALID_RESOURCE_TYPES = {'dashboard', 'etl_flow', 'report'}


@method_decorator(csrf_exempt, name='dispatch')
class ResourceListView(View):
    def get(self, request, ws_id):
        try:
            ws = Workspace.objects.get(id=ws_id)
            resources = ws.resources.all()
            return success_response({'items': [r.to_dict() for r in resources], 'total': resources.count()})
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)

    def post(self, request, ws_id):
        if not has_permission(request, 'workspace:share_resource'):
            return error_response('权限不足，需要 workspace:share_resource', 403)
        try:
            ws = Workspace.objects.get(id=ws_id)
            data = get_json_body(request)
            resource_type = data.get('resource_type', '')
            resource_id = data.get('resource_id')
            resource_name = (data.get('resource_name') or '').strip()

            errors = []
            if resource_type not in VALID_RESOURCE_TYPES:
                errors.append({'field': 'resource_type', 'message': '无效的资源类型'})
            if not resource_id:
                errors.append({'field': 'resource_id', 'message': '资源ID必填'})
            if not resource_name:
                errors.append({'field': 'resource_name', 'message': '资源名称必填'})
            if errors:
                return error_response('参数校验失败', 400, errors)

            resource = SharedResource.objects.create(
                workspace=ws, resource_type=resource_type, resource_id=int(resource_id),
                resource_name=resource_name, shared_by=data.get('shared_by', 'admin'),
            )
            return success_response(resource.to_dict(), '共享成功', 201)
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)


@method_decorator(csrf_exempt, name='dispatch')
class ResourceDetailView(View):
    def delete(self, request, ws_id, resource_id):
        if not has_permission(request, 'workspace:share_resource'):
            return error_response('权限不足', 403)
        try:
            resource = SharedResource.objects.get(id=resource_id, workspace_id=ws_id)
            resource.delete()
            return success_response(None, '取消共享')
        except SharedResource.DoesNotExist:
            return error_response('共享资源不存在', 404)
