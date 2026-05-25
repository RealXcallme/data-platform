"""Collaboration Task API Views"""
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import Workspace, CollaborationTask
from common.response import success_response, error_response, get_json_body
from permissions.decorators import has_permission

VALID_STATUSES = {'todo', 'doing', 'done', 'blocked'}
VALID_PRIORITIES = {'low', 'medium', 'high'}


@method_decorator(csrf_exempt, name='dispatch')
class TaskListView(View):
    def get(self, request, ws_id):
        try:
            ws = Workspace.objects.get(id=ws_id)
            status = request.GET.get('status', '').strip()
            assignee = request.GET.get('assignee', '').strip()
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))

            qs = ws.tasks.all()
            if status:
                qs = qs.filter(status=status)
            if assignee:
                qs = qs.filter(assignee=assignee)

            total = qs.count()
            offset = (page - 1) * page_size
            items = [t.to_dict() for t in qs[offset:offset + page_size]]

            return success_response({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)

    def post(self, request, ws_id):
        if not has_permission(request, 'workspace:assign_task'):
            return error_response('权限不足，需要 workspace:assign_task', 403)
        try:
            ws = Workspace.objects.get(id=ws_id)
            data = get_json_body(request)
            title = (data.get('title') or '').strip()
            status = data.get('status', 'todo')
            priority = data.get('priority', 'medium')

            if not title:
                return error_response('任务标题不能为空', 400)
            if status not in VALID_STATUSES:
                return error_response('无效的任务状态', 400)
            if priority not in VALID_PRIORITIES:
                return error_response('无效的优先级', 400)

            task = CollaborationTask.objects.create(
                workspace=ws, title=title,
                description=data.get('description', ''),
                assignee=data.get('assignee', ''),
                status=status, priority=priority,
                due_date=data.get('due_date'),
                created_by=data.get('created_by', 'admin'),
            )
            return success_response(task.to_dict(), '创建成功', 201)
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)


@method_decorator(csrf_exempt, name='dispatch')
class TaskDetailView(View):
    def put(self, request, ws_id, task_id):
        if not has_permission(request, 'workspace:assign_task'):
            return error_response('权限不足', 403)
        try:
            task = CollaborationTask.objects.get(id=task_id, workspace_id=ws_id)
            data = get_json_body(request)
            for f in ['title', 'description', 'assignee', 'created_by']:
                if f in data and data[f] is not None:
                    setattr(task, f, data[f])
            if 'status' in data and data['status'] in VALID_STATUSES:
                task.status = data['status']
            if 'priority' in data and data['priority'] in VALID_PRIORITIES:
                task.priority = data['priority']
            if 'due_date' in data:
                task.due_date = data['due_date']
            task.save()
            return success_response(task.to_dict(), '更新成功')
        except CollaborationTask.DoesNotExist:
            return error_response('任务不存在', 404)

    def delete(self, request, ws_id, task_id):
        if not has_permission(request, 'workspace:assign_task'):
            return error_response('权限不足', 403)
        try:
            task = CollaborationTask.objects.get(id=task_id, workspace_id=ws_id)
            task.delete()
            return success_response(None, '删除成功')
        except CollaborationTask.DoesNotExist:
            return error_response('任务不存在', 404)
