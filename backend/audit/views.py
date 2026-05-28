"""Audit Log API Views"""
from django.views import View
from django.db.models import Q

from common.mixins import PermissionMixin
from .models import AuditLog
from common.response import success_response, error_response


class AuditLogListView(PermissionMixin, View):
    """GET /api/v1/audit-logs/"""
    permission_required = 'audit:view'

    def get(self, request):
        try:
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            module = request.GET.get('module', '').strip()
            action = request.GET.get('action', '').strip()
            operator = request.GET.get('operator', '').strip()
            status = request.GET.get('status', '').strip()
            method = request.GET.get('method', '').strip()
            start_date = request.GET.get('start_date', '').strip()
            end_date = request.GET.get('end_date', '').strip()

            qs = AuditLog.objects.all()
            if module:   qs = qs.filter(module=module)
            if action:   qs = qs.filter(action=action)
            if operator: qs = qs.filter(operator__icontains=operator)
            if status:   qs = qs.filter(status=status)
            if method:   qs = qs.filter(method=method)
            if start_date: qs = qs.filter(created_at__date__gte=start_date)
            if end_date:   qs = qs.filter(created_at__date__lte=end_date)

            total = qs.count()
            offset = (page - 1) * page_size
            items = [a.to_dict() for a in qs[offset:offset + page_size]]

            return success_response({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)
