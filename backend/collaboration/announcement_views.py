"""Workspace Announcement API Views"""
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Q

from .models import Workspace, Announcement
from common.response import success_response, error_response, get_json_body
from permissions.decorators import has_permission


@method_decorator(csrf_exempt, name='dispatch')
class AnnouncementListView(View):
    def get(self, request, ws_id):
        try:
            ws = Workspace.objects.get(id=ws_id)
            search = request.GET.get('search', '').strip()
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))

            qs = ws.announcements.all()
            if search:
                qs = qs.filter(Q(title__icontains=search) | Q(content__icontains=search))

            total = qs.count()
            offset = (page - 1) * page_size
            items = [a.to_dict() for a in qs[offset:offset + page_size]]

            return success_response({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)

    def post(self, request, ws_id):
        try:
            ws = Workspace.objects.get(id=ws_id)
            data = get_json_body(request)

            title = (data.get('title') or '').strip()
            if not title:
                return error_response('公告标题不能为空', 400, [{'field': 'title', 'message': '必填'}])

            ann = Announcement.objects.create(
                workspace=ws,
                title=title,
                content=data.get('content', ''),
                author=data.get('author', 'admin'),
                pinned=data.get('pinned', False),
            )
            return success_response(ann.to_dict(), '发布成功', 201)
        except Workspace.DoesNotExist:
            return error_response('工作空间不存在', 404)
        except Exception as e:
            return error_response(f'发布失败: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class AnnouncementDetailView(View):
    def put(self, request, ws_id, ann_id):
        try:
            ann = Announcement.objects.get(id=ann_id, workspace_id=ws_id)
            data = get_json_body(request)
            if 'title' in data and data['title'] is not None:
                ann.title = data['title'].strip()
            if 'content' in data:
                ann.content = data['content']
            if 'pinned' in data:
                ann.pinned = data['pinned']
            ann.save()
            return success_response(ann.to_dict(), '更新成功')
        except Announcement.DoesNotExist:
            return error_response('公告不存在', 404)
        except Exception as e:
            return error_response(f'更新失败: {str(e)}', 500)

    def delete(self, request, ws_id, ann_id):
        try:
            ann = Announcement.objects.get(id=ann_id, workspace_id=ws_id)
            ann.delete()
            return success_response(None, '删除成功')
        except Announcement.DoesNotExist:
            return error_response('公告不存在', 404)
