"""Workspace Member API Views"""
from django.views import View

from common.mixins import PermissionMixin
from .models import Workspace, WorkspaceMember
from common.response import success_response, error_response, get_json_body


class MemberListView(PermissionMixin, View):
    permission_map = {'GET': 'workspace:view', 'POST': 'workspace:manage_members'}
    def get(self, request, ws_id):
        try:
            ws = Workspace.objects.get(id=ws_id)
            members = ws.members.all()
            return success_response({'items': [m.to_dict() for m in members], 'total': members.count()})
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)

    def post(self, request, ws_id):
        try:
            ws = Workspace.objects.get(id=ws_id)
            data = get_json_body(request)
            username = (data.get('username') or '').strip()
            role = data.get('role', 'member')
            if not username:
                return error_response('用户名不能为空', 400)

            if WorkspaceMember.objects.filter(workspace=ws, username=username).exists():
                return error_response('该用户已是成员', 400)

            member = WorkspaceMember.objects.create(workspace=ws, username=username, role=role)
            return success_response(member.to_dict(), '添加成功', 201)
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)
        except Exception as e:
            return error_response(f'添加失败: {str(e)}', 500)


class MemberDetailView(PermissionMixin, View):
    permission_required = 'workspace:manage_members'

    def delete(self, request, ws_id, member_id):
        try:
            member = WorkspaceMember.objects.get(id=member_id, workspace_id=ws_id)
            member.delete()
            return success_response(None, '移除成功')
        except WorkspaceMember.DoesNotExist:
            return error_response('成员不存在', 404)
