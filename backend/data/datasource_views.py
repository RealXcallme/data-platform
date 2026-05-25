"""DataSource CRUD API Views"""
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Q

from .models import DataSource
from common.response import success_response, error_response, get_json_body
from permissions.decorators import has_permission


@method_decorator(csrf_exempt, name='dispatch')
class DataSourceListView(View):
    """数据源列表 + 新建"""

    def get(self, request):
        """GET /api/v1/datasources/ — 分页列表"""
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

            return success_response({
                'items': items,
                'total': total,
                'page': page,
                'page_size': page_size
            })
        except Exception as e:
            return error_response(f'Failed to list datasources: {str(e)}', 500)

    def post(self, request):
        """POST /api/v1/datasources/ — 新建数据源"""
        if not has_permission(request, 'datasource:create'):
            return error_response('权限不足，需要 datasource:create', 403)
        try:
            data = get_json_body(request)

            name = data.get('name', '').strip()
            ds_type = data.get('type', '').strip()
            host = data.get('host', '').strip()

            if not name:
                return error_response('数据源名称不能为空', 400, [{'field': 'name', 'message': '必填'}])
            if not ds_type:
                return error_response('数据源类型不能为空', 400, [{'field': 'type', 'message': '必填'}])
            if not host:
                return error_response('主机地址不能为空', 400, [{'field': 'host', 'message': '必填'}])

            ds = DataSource.objects.create(
                name=name,
                type=ds_type,
                host=host,
                port=int(data.get('port', 0)),
                database=data.get('database', ''),
                username=data.get('username', ''),
                password=data.get('password', ''),
                description=data.get('description', ''),
                status='unknown'
            )

            return success_response(ds.to_dict(include_password=False), '创建成功', 201)
        except Exception as e:
            return error_response(f'Failed to create datasource: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class DataSourceDetailView(View):
    """数据源详情 + 编辑 + 删除"""

    def get(self, request, ds_id):
        """GET /api/v1/datasources/{id}/ — 详情"""
        try:
            ds = DataSource.objects.get(id=ds_id)
            return success_response(ds.to_dict(include_password=False))
        except DataSource.DoesNotExist:
            return error_response('数据源不存在', 404)
        except Exception as e:
            return error_response(f'Failed to get datasource: {str(e)}', 500)

    def put(self, request, ds_id):
        """PUT /api/v1/datasources/{id}/ — 编辑"""
        try:
            ds = DataSource.objects.get(id=ds_id)
            data = get_json_body(request)

            # 基础字段
            for field in ['name', 'type', 'host', 'database', 'username', 'description']:
                if field in data and data[field] is not None:
                    setattr(ds, field, data[field])

            if 'port' in data and data['port'] is not None:
                ds.port = int(data['port'])

            if 'status' in data and data['status']:
                ds.status = data['status']

            # 密码：非空才更新
            new_password = data.get('password', '')
            if new_password and new_password.strip():
                ds.password = new_password

            ds.save()
            return success_response(ds.to_dict(include_password=False), '更新成功')
        except DataSource.DoesNotExist:
            return error_response('数据源不存在', 404)
        except Exception as e:
            return error_response(f'Failed to update datasource: {str(e)}', 500)

    def delete(self, request, ds_id):
        """DELETE /api/v1/datasources/{id}/ — 删除"""
        if not has_permission(request, 'datasource:delete'):
            return error_response('权限不足，需要 datasource:delete', 403)
        try:
            ds = DataSource.objects.get(id=ds_id)
            ds.delete()
            return success_response(None, '删除成功')
        except DataSource.DoesNotExist:
            return error_response('数据源不存在', 404)
        except Exception as e:
            return error_response(f'Failed to delete datasource: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class DataSourceTestConnectionView(View):
    """测试连接（桩实现）"""

    def post(self, request, ds_id):
        """POST /api/v1/datasources/{id}/test/"""
        try:
            ds = DataSource.objects.get(id=ds_id)
            # 桩实现：始终返回成功
            # TODO: 后续根据 ds.type 调用真实的连接检测
            return success_response({
                'datasource_id': ds.id,
                'datasource_name': ds.name,
                'type': ds.type,
                'host': ds.host,
                'port': ds.port,
                'reachable': True,
                'latency_ms': 12,
                'message': f'{ds.type} 连接正常 ({ds.host}:{ds.port})'
            }, '连接测试通过')
        except DataSource.DoesNotExist:
            return error_response('数据源不存在', 404)
        except Exception as e:
            return error_response(f'Test connection failed: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class DataSourceHealthView(View):
    """数据源健康检查（批量）"""

    def get(self, request):
        """GET /api/v1/datasources/health/"""
        try:
            sources = DataSource.objects.all()
            items = []
            for ds in sources:
                items.append({
                    'id': ds.id,
                    'name': ds.name,
                    'type': ds.type,
                    'status': ds.status,
                    'host': ds.host,
                    'port': ds.port,
                })

            healthy = sum(1 for d in items if d['status'] == 'healthy')
            abnormal = sum(1 for d in items if d['status'] == 'abnormal')
            unknown = sum(1 for d in items if d['status'] == 'unknown')

            return success_response({
                'items': items,
                'total': len(items),
                'healthy': healthy,
                'abnormal': abnormal,
                'unknown': unknown
            })
        except Exception as e:
            return error_response(f'Health check failed: {str(e)}', 500)
