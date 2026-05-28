# -*- coding: utf-8 -*-
"""Dashboard versioning + export + share — V1.0 implementations.

Endpoints (mounted in analytics/urls.py):
  GET  /dashboards/<id>/versions/                    list versions
  POST /dashboards/<id>/versions/                    save current snapshot
  GET  /dashboards/<id>/versions/<vid>/diff/?against=<vid2>   diff two versions
  POST /dashboards/<id>/versions/<vid>/rollback/     rollback to version

  GET  /dashboards/<id>/exports/                     list exports
  POST /dashboards/<id>/exports/                     create export (csv/json/png/pdf)

  GET  /dashboards/<id>/shares/                      list shares
  POST /dashboards/<id>/shares/                      create share (token + optional password)
  DELETE /dashboards/<id>/shares/<sid>/              revoke share
"""
import json
import logging
import secrets
from datetime import datetime, timedelta, timezone

from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from common.response import success_response, error_response
from .models import Dashboard, DashboardVersion, DashboardExport, DashboardShare

logger = logging.getLogger('api')


def _snapshot(dashboard):
    """完整序列化 dashboard + widget。"""
    return {
        'name': dashboard.name,
        'description': dashboard.description,
        'layout_json': dashboard.layout_json,
        'status': dashboard.status,
        'widgets': [w.to_dict() for w in dashboard.widgets.all()],
    }


# ============================================================
# Versions
# ============================================================

class VersionListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, dashboard_id):
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id)
        qs = dashboard.versions.all()
        items = [v.to_dict() for v in qs]
        return success_response({'items': items, 'total': len(items)}, request=request)

    def post(self, request, dashboard_id):
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id)
        note = (request.data or {}).get('note', '')
        last = dashboard.versions.order_by('-version_no').first()
        next_no = (last.version_no + 1) if last else 1
        v = DashboardVersion.objects.create(
            dashboard=dashboard, version_no=next_no, note=note,
            snapshot=_snapshot(dashboard),
            created_by=request.user if request.user.is_authenticated else None,
        )
        return success_response(v.to_dict(include_snapshot=False), '版本已保存', code=201, request=request)


class VersionDiffView(APIView):
    """GET /dashboards/<id>/versions/<vid>/diff/?against=<other_vid>"""
    permission_classes = [IsAuthenticated]

    def get(self, request, dashboard_id, version_id):
        v_left = get_object_or_404(DashboardVersion, pk=version_id, dashboard_id=dashboard_id)
        other = request.query_params.get('against')
        if other:
            v_right = get_object_or_404(DashboardVersion, pk=other, dashboard_id=dashboard_id)
            right_snap = v_right.snapshot
        else:
            # diff against current dashboard state
            v_right = None
            right_snap = _snapshot(v_left.dashboard)

        # Simple JSON diff: top-level field changes + widget id-keyed diff
        diff = {}
        for k in set(list(v_left.snapshot.keys()) + list(right_snap.keys())):
            if k == 'widgets':
                continue
            lv = v_left.snapshot.get(k)
            rv = right_snap.get(k)
            if lv != rv:
                diff[k] = {'left': lv, 'right': rv}

        left_widgets = {w.get('id'): w for w in v_left.snapshot.get('widgets', [])}
        right_widgets = {w.get('id'): w for w in right_snap.get('widgets', [])}
        widget_diff = {'added': [], 'removed': [], 'changed': []}
        for wid, lw in left_widgets.items():
            rw = right_widgets.get(wid)
            if rw is None:
                widget_diff['removed'].append(lw)
            elif rw != lw:
                widget_diff['changed'].append({'id': wid, 'left': lw, 'right': rw})
        for wid, rw in right_widgets.items():
            if wid not in left_widgets:
                widget_diff['added'].append(rw)

        return success_response({
            'left':  {'version_id': v_left.id, 'version_no': v_left.version_no},
            'right': {'version_id': v_right.id, 'version_no': v_right.version_no} if v_right
                     else {'version_id': None, 'version_no': 'current'},
            'fields': diff,
            'widgets': widget_diff,
        }, request=request)


class VersionRollbackView(APIView):
    """POST /dashboards/<id>/versions/<vid>/rollback/  把 dashboard 内容回滚到指定版本。"""
    permission_classes = [IsAuthenticated]

    def post(self, request, dashboard_id, version_id):
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id)
        v = get_object_or_404(DashboardVersion, pk=version_id, dashboard_id=dashboard_id)
        snap = v.snapshot or {}

        # 先保存当前状态为新版本（防止丢失）
        last = dashboard.versions.order_by('-version_no').first()
        next_no = (last.version_no + 1) if last else 1
        DashboardVersion.objects.create(
            dashboard=dashboard, version_no=next_no,
            note=f'auto-snapshot before rollback to v{v.version_no}',
            snapshot=_snapshot(dashboard),
            created_by=request.user if request.user.is_authenticated else None,
        )

        # 回滚 dashboard 字段
        dashboard.name = snap.get('name', dashboard.name)
        dashboard.description = snap.get('description', dashboard.description)
        dashboard.layout_json = snap.get('layout_json', dashboard.layout_json)
        dashboard.status = snap.get('status', dashboard.status)
        dashboard.save()

        # 回滚 widget：删除现有，按 snapshot 重建
        from .models import ChartWidget
        dashboard.widgets.all().delete()
        for w in snap.get('widgets', []):
            ChartWidget.objects.create(
                dashboard=dashboard,
                title=w.get('title', ''),
                chart_type=w.get('chart_type', 'line'),
                data_source_type=w.get('data_source_type', 'mock'),
                config_json=w.get('config_json', {}),
                position=w.get('position', 0),
            )

        return success_response({
            'dashboard': dashboard.to_dict(include_widgets=True),
            'rolled_back_to_version': v.version_no,
            'auto_backup_version': next_no,
        }, '已回滚', request=request)


# ============================================================
# Exports
# ============================================================

class ExportListCreateView(APIView):
    """GET / POST /dashboards/<id>/exports/"""
    permission_classes = [IsAuthenticated]

    def get(self, request, dashboard_id):
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id)
        items = [e.to_dict() for e in dashboard.exports.all()[:50]]
        return success_response({'items': items, 'total': len(items)}, request=request)

    def post(self, request, dashboard_id):
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id)
        fmt = ((request.data or {}).get('format') or 'csv').lower()
        if fmt in ('png', 'pdf'):
            exp = DashboardExport.objects.create(
                dashboard=dashboard, format=fmt, status='unsupported',
                message=f'{fmt.upper()} 导出在 V1.0 暂未支持',
                created_by=request.user if request.user.is_authenticated else None,
            )
            return success_response(exp.to_dict(), 'V1.0 暂不支持该格式', code=200, request=request)

        if fmt not in ('csv', 'json'):
            return error_response('format 必须是 csv|json|png|pdf', 400, request=request)

        widgets = list(dashboard.widgets.all().values(
            'id', 'title', 'chart_type', 'data_source_type', 'position'
        ))
        if fmt == 'json':
            payload = json.dumps({
                'dashboard': dashboard.to_dict(include_widgets=False),
                'widgets': widgets,
            }, ensure_ascii=False, indent=2)
        else:  # csv
            cols = ['id', 'title', 'chart_type', 'data_source_type', 'position']
            lines = [','.join(cols)]
            for w in widgets:
                lines.append(','.join(str(w.get(c, '')).replace(',', ';') for c in cols))
            payload = '\n'.join(lines)

        exp = DashboardExport.objects.create(
            dashboard=dashboard, format=fmt, status='completed',
            payload_size=len(payload), payload=payload,
            message=f'{fmt} 导出成功',
            created_by=request.user if request.user.is_authenticated else None,
        )
        return success_response(exp.to_dict(include_payload=True), '导出成功', code=201, request=request)


# ============================================================
# Shares
# ============================================================

class ShareListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, dashboard_id):
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id)
        items = [s.to_dict() for s in dashboard.shares.all()[:50]]
        return success_response({'items': items, 'total': len(items)}, request=request)

    def post(self, request, dashboard_id):
        dashboard = get_object_or_404(Dashboard, pk=dashboard_id)
        data = request.data or {}
        ttl_hours = int(data.get('ttl_hours') or 24)
        ttl_hours = max(1, min(ttl_hours, 24 * 30))
        token = secrets.token_urlsafe(24)
        share = DashboardShare.objects.create(
            dashboard=dashboard, token=token,
            password=(data.get('password') or '')[:64],
            expires_at=datetime.now(timezone.utc) + timedelta(hours=ttl_hours),
            ip_whitelist=(data.get('ip_whitelist') or '')[:500],
            created_by=request.user if request.user.is_authenticated else None,
        )
        return success_response(share.to_dict(), '分享链接已生成', code=201, request=request)


class ShareDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, dashboard_id, share_id):
        share = get_object_or_404(DashboardShare, pk=share_id, dashboard_id=dashboard_id)
        share.revoked = True
        share.save(update_fields=['revoked'])
        return success_response(share.to_dict(), '分享已撤销', request=request)
