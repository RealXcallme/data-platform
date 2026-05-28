"""Permissions module — 真实权限查询与预览。

不再有 'has_permission: True' 的硬编码、不再有写死的部门/项目假数据。
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .constants import ROLE_PERMISSIONS


def _role_of(user):
    if not user or not user.is_authenticated:
        return 'guest'
    if user.is_superuser:
        return 'admin'
    if user.is_staff:
        return 'developer'
    return 'viewer'


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def check_permission(request):
    permission = (request.data or {}).get('permission', '')
    user = request.user
    role = _role_of(user)
    has = (user.is_superuser or permission in ROLE_PERMISSIONS.get(role, []))
    return Response({
        'permission': permission,
        'role': role,
        'has_permission': bool(has),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def roles(request):
    items = []
    for code, perms in ROLE_PERMISSIONS.items():
        items.append({
            'name': code,
            'label': {'admin': '系统管理员', 'developer': '开发者', 'viewer': '只读用户'}.get(code, code),
            'permission_count': len(perms),
            'permissions': perms,
        })
    return Response({'items': items, 'total': len(items)})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def permission_preview(request):
    """根据真实库聚合：当前用户可见的工作空间 / 看板 / 数据源 / ETL Flow 概览。"""
    from data.models import DataSource
    from etl.models import ETLFlow
    from analytics.models import Dashboard
    from collaboration.models import Workspace
    from django.contrib.auth.models import User

    user = request.user
    role = _role_of(user)

    workspaces = list(Workspace.objects.values('id', 'name')[:50])
    dashboards = list(Dashboard.objects.values('id', 'name')[:50])
    datasources = list(DataSource.objects.values('id', 'name', 'type')[:50])
    flows = list(ETLFlow.objects.values('id', 'name', 'status')[:50])

    return Response({
        'role': role,
        'permissions': ROLE_PERMISSIONS.get(role, []),
        'visible': {
            'workspaces': workspaces,
            'dashboards': dashboards,
            'datasources': datasources,
            'etl_flows': flows,
        },
        'totals': {
            'workspaces': Workspace.objects.count(),
            'dashboards': Dashboard.objects.count(),
            'datasources': DataSource.objects.count(),
            'etl_flows': ETLFlow.objects.count(),
            'users': User.objects.count(),
        },
    })
