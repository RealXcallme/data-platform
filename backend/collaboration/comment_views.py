"""Workspace Comment API Views"""
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import Workspace, Comment
from common.response import success_response, error_response, get_json_body
from permissions.decorators import has_permission

VALID_RESOURCE_TYPES = {'task', 'resource', 'announcement'}

@method_decorator(csrf_exempt, name='dispatch')
class CommentListView(View):
    def get(self, request, ws_id):
        try:
            ws = Workspace.objects.get(id=ws_id)
            resource_type = request.GET.get('resource_type', '').strip()
            resource_id = request.GET.get('resource_id', '').strip()
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 50))

            qs = ws.comments.all()
            if resource_type:
                qs = qs.filter(resource_type=resource_type)
            if resource_id:
                qs = qs.filter(resource_id=int(resource_id))

            total = qs.count()
            offset = (page - 1) * page_size
            items = [c.to_dict() for c in qs[offset:offset + page_size]]

            return success_response({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)

    def post(self, request, ws_id):
        if not has_permission(request, 'workspace:comment'):
            return error_response('权限不足，需要 workspace:comment', 403)
        try:
            ws = Workspace.objects.get(id=ws_id)
            data = get_json_body(request)
            content = (data.get('content') or '').strip()
            resource_type = data.get('resource_type', '')
            resource_id = data.get('resource_id')

            errors = []
            if not content:
                errors.append({'field': 'content', 'message': '评论内容不能为空'})
            if resource_type not in VALID_RESOURCE_TYPES:
                errors.append({'field': 'resource_type', 'message': '无效的资源类型'})
            if not resource_id:
                errors.append({'field': 'resource_id', 'message': '资源ID必填'})
            if errors:
                return error_response('参数校验失败', 400, errors)

            comment = Comment.objects.create(
                workspace=ws, resource_type=resource_type, resource_id=int(resource_id),
                content=content, author=data.get('author', 'admin'),
                parent_id=data.get('parent_id'),
            )
            return success_response(comment.to_dict(), '评论成功', 201)
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)
