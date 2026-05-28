"""DataSource CRUD + Test Connection + Health API Views — PermissionMixin"""
from django.views import View
from django.db.models import Q

from common.mixins import PermissionMixin
from .models import DataSource
from common.response import success_response, error_response, get_json_body


# ==================== List + Create ====================

class DataSourceListView(PermissionMixin, View):
    """GET 列表 + POST 新建"""
    permission_map = {'GET': 'datasource:view', 'POST': 'datasource:create'}

    def get(self, request):
        try:
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            search = request.GET.get('search', '').strip()
            ds_type = request.GET.get('type', '').strip()
            status = request.GET.get('status', '').strip()

            qs = DataSource.objects.all()

            if search:
                qs = qs.filter(Q(name__icontains=search) | Q(host__icontains=search))
            if ds_type:
                qs = qs.filter(type=ds_type)
            if status:
                qs = qs.filter(status=status)

            total = qs.count()
            offset = (page - 1) * page_size
            items = [ds.to_dict() for ds in qs[offset:offset + page_size]]

            return success_response({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)

    def post(self, request):
        try:
            data = get_json_body(request)

            name = (data.get('name') or '').strip()
            ds_type = (data.get('type') or '').strip()
            host = (data.get('host') or '').strip()
            port = data.get('port')
            database = data.get('database', '')
            username = data.get('username', '')
            password = data.get('password', '')

            errors = []
            if not name:
                errors.append({'field': 'name', 'message': '数据源名称不能为空'})
            if not ds_type:
                errors.append({'field': 'type', 'message': '数据源类型不能为空'})
            if not host:
                errors.append({'field': 'host', 'message': '主机地址不能为空'})
            if not port:
                errors.append({'field': 'port', 'message': '端口不能为空'})
            if errors:
                return error_response('参数校验失败', 400, errors)

            ds = DataSource.objects.create(
                name=name,
                type=ds_type,
                host=host,
                port=int(port),
                database=database,
                username=username,
                password=password,
                description=data.get('description', ''),
                enabled=data.get('enabled', True),
            )
            return success_response(ds.to_dict(), '创建成功', 201)
        except Exception as e:
            return error_response(f'创建失败: {str(e)}', 500)


# ==================== Detail + Update + Delete ====================

class DataSourceDetailView(PermissionMixin, View):
    """GET 详情 + PUT 编辑 + DELETE 删除"""
    permission_map = {
        'GET': 'datasource:view',
        'PUT': 'datasource:update',
        'DELETE': 'datasource:delete',
    }

    def get(self, request, ds_id):
        try:
            ds = DataSource.objects.get(id=ds_id)
            return success_response(ds.to_dict())
        except DataSource.DoesNotExist:
            return error_response('数据源不存在', 404)
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)

    def put(self, request, ds_id):
        try:
            ds = DataSource.objects.get(id=ds_id)
            data = get_json_body(request)

            str_fields = ['name', 'type', 'host', 'database', 'username', 'description']
            for f in str_fields:
                if f in data and data[f] is not None:
                    setattr(ds, f, data[f])

            if 'port' in data and data['port'] is not None:
                ds.port = int(data['port'])
            if 'password' in data and data['password'] is not None and data['password']:
                ds.set_password(data['password'])
            if 'enabled' in data and data['enabled'] is not None:
                ds.enabled = bool(data['enabled'])

            ds.save()
            ds.refresh_from_db()
            return success_response(ds.to_dict(), '更新成功')
        except DataSource.DoesNotExist:
            return error_response('数据源不存在', 404)
        except Exception as e:
            return error_response(f'更新失败: {str(e)}', 500)

    def delete(self, request, ds_id):
        try:
            ds = DataSource.objects.get(id=ds_id)
            ds.delete()
            return success_response(None, '删除成功')
        except DataSource.DoesNotExist:
            return error_response('数据源不存在', 404)
        except Exception as e:
            return error_response(f'删除失败: {str(e)}', 500)


# ==================== Test Connection ====================

class DataSourceTestConnectionView(PermissionMixin, View):
    """POST /api/v1/datasources/{id}/test/ — 连通性测试（桩）"""
    permission_required = 'datasource:view'

    def post(self, request, ds_id):
        try:
            ds = DataSource.objects.get(id=ds_id)
            import socket
            import time
            start = time.time()
            try:
                sock = socket.create_connection((ds.host, ds.port), timeout=5)
                sock.close()
                reachable = True
                latency_ms = round((time.time() - start) * 1000)
            except Exception:
                reachable = False
                latency_ms = None
            return success_response({
                'datasource_id': ds.id,
                'name': ds.name,
                'host': ds.host,
                'port': ds.port,
                'reachable': reachable,
                'latency_ms': latency_ms,
            })
        except DataSource.DoesNotExist:
            return error_response('数据源不存在', 404)
        except Exception as e:
            return error_response(f'测试失败: {str(e)}', 500)


# ==================== Health ====================

class DataSourceHealthView(PermissionMixin, View):
    """GET /api/v1/datasources/health/ — 健康概览"""
    permission_required = 'datasource:view'

    def get(self, request):
        try:
            total = DataSource.objects.count()
            healthy = DataSource.objects.filter(status='online').count()
            abnormal = DataSource.objects.filter(status='offline').count()
            unknown = DataSource.objects.filter(status='unknown').count()
            return success_response({
                'total': total,
                'healthy': healthy,
                'abnormal': abnormal,
                'unknown': unknown,
            })
        except Exception as e:
            return error_response(f'健康检查失败: {str(e)}', 500)
