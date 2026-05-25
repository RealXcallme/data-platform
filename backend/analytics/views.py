"""Analytics API Views — Dashboard CRUD + Widget CRUD + Mock Data"""
import random
from datetime import datetime

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Q

from .models import Dashboard, ChartWidget
from common.response import success_response, error_response, get_json_body

VALID_CHART_TYPES = {'line', 'bar', 'pie'}

# ==================== Dashboard List + Create ====================

@method_decorator(csrf_exempt, name='dispatch')
class DashboardListView(View):
    def get(self, request):
        try:
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            search = request.GET.get('search', '').strip()

            qs = Dashboard.objects.all()
            if search:
                qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search))

            total = qs.count()
            offset = (page - 1) * page_size
            items = [d.to_dict(include_widgets=False) for d in qs[offset:offset + page_size]]

            return success_response({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)

    def post(self, request):
        try:
            data = get_json_body(request)
            name = (data.get('name') or '').strip()
            if not name:
                return error_response('看板名称不能为空', 400, [{'field': 'name', 'message': '必填'}])

            db = Dashboard.objects.create(
                name=name,
                description=data.get('description', ''),
                layout_json=data.get('layout_json') or {},
                status='draft',
            )
            return success_response(db.to_dict(include_widgets=True), '创建成功', 201)
        except Exception as e:
            return error_response(f'创建失败: {str(e)}', 500)


# ==================== Dashboard Detail + Update + Delete ====================

@method_decorator(csrf_exempt, name='dispatch')
class DashboardDetailView(View):
    def get(self, request, db_id):
        try:
            db = Dashboard.objects.prefetch_related('widgets').get(id=db_id)
            return success_response(db.to_dict(include_widgets=True))
        except Dashboard.DoesNotExist:
            return error_response('看板不存在', 404)
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)

    def put(self, request, db_id):
        try:
            db = Dashboard.objects.get(id=db_id)
            data = get_json_body(request)
            if 'name' in data and data['name'] is not None:
                db.name = data['name'].strip()
            if 'description' in data:
                db.description = data['description']
            if 'layout_json' in data:
                db.layout_json = data['layout_json']
            if 'status' in data and data['status']:
                db.status = data['status']
            db.save()
            db.refresh_from_db()
            return success_response(db.to_dict(include_widgets=True), '更新成功')
        except Dashboard.DoesNotExist:
            return error_response('看板不存在', 404)
        except Exception as e:
            return error_response(f'更新失败: {str(e)}', 500)

    def delete(self, request, db_id):
        try:
            db = Dashboard.objects.get(id=db_id)
            db.delete()  # CASCADE deletes widgets
            return success_response(None, '删除成功')
        except Dashboard.DoesNotExist:
            return error_response('看板不存在', 404)
        except Exception as e:
            return error_response(f'删除失败: {str(e)}', 500)


# ==================== Widget List + Create ====================

@method_decorator(csrf_exempt, name='dispatch')
class WidgetListView(View):
    """GET /api/v1/dashboards/{id}/widgets/ — 看板的 widgets"""

    def get(self, request, db_id):
        try:
            db = Dashboard.objects.get(id=db_id)
            widgets = db.widgets.all()
            return success_response({'items': [w.to_dict() for w in widgets], 'total': widgets.count()})
        except Dashboard.DoesNotExist:
            return error_response('看板不存在', 404)
        except Exception as e:
            return error_response(f'查询失败: {str(e)}', 500)

    def post(self, request, db_id):
        try:
            db = Dashboard.objects.get(id=db_id)
            data = get_json_body(request)

            title = (data.get('title') or '').strip()
            chart_type = (data.get('chart_type') or '').strip()
            source_type = data.get('data_source_type', 'mock')

            errors = []
            if not title:
                errors.append({'field': 'title', 'message': '图表标题不能为空'})
            if chart_type not in VALID_CHART_TYPES:
                errors.append({'field': 'chart_type', 'message': '无效的图表类型，仅支持 line/bar/pie'})
            if source_type != 'mock':
                errors.append({'field': 'data_source_type', 'message': '当前仅支持 mock 数据源'})
            if errors:
                return error_response('参数校验失败', 400, errors)

            widget = ChartWidget.objects.create(
                dashboard=db,
                title=title,
                chart_type=chart_type,
                data_source_type='mock',
                config_json=data.get('config_json') or {},
                position=data.get('position', db.widgets.count()),
            )
            return success_response(widget.to_dict(), '创建成功', 201)
        except Dashboard.DoesNotExist:
            return error_response('看板不存在', 404)
        except Exception as e:
            return error_response(f'创建失败: {str(e)}', 500)


# ==================== Widget Detail + Update + Delete ====================

@method_decorator(csrf_exempt, name='dispatch')
class WidgetDetailView(View):
    def put(self, request, widget_id):
        try:
            widget = ChartWidget.objects.get(id=widget_id)
            data = get_json_body(request)

            if 'title' in data and data['title'] is not None:
                widget.title = data['title'].strip()
            if 'chart_type' in data:
                if data['chart_type'] not in VALID_CHART_TYPES:
                    return error_response('无效的图表类型，仅支持 line/bar/pie', 400)
                widget.chart_type = data['chart_type']
            if 'config_json' in data:
                widget.config_json = data['config_json']
            if 'position' in data:
                widget.position = data['position']

            widget.save()
            return success_response(widget.to_dict(), '更新成功')
        except ChartWidget.DoesNotExist:
            return error_response('图表不存在', 404)
        except Exception as e:
            return error_response(f'更新失败: {str(e)}', 500)

    def delete(self, request, widget_id):
        try:
            widget = ChartWidget.objects.get(id=widget_id)
            widget.delete()
            return success_response(None, '删除成功')
        except ChartWidget.DoesNotExist:
            return error_response('图表不存在', 404)
        except Exception as e:
            return error_response(f'删除失败: {str(e)}', 500)


# ==================== Widget Data API ====================

@method_decorator(csrf_exempt, name='dispatch')
class WidgetDataView(View):
    """POST /api/v1/widgets/{id}/data/ — 返回 ECharts-ready 数据"""

    def post(self, request, widget_id):
        try:
            widget = ChartWidget.objects.get(id=widget_id)
            data = generate_mock_data(widget.chart_type, widget.title)
            return success_response(data)
        except ChartWidget.DoesNotExist:
            return error_response('图表不存在', 404)
        except Exception as e:
            return error_response(f'数据获取失败: {str(e)}', 500)


def generate_mock_data(chart_type, title):
    months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']
    categories = ['华北', '华南', '华东', '西部', '华中', '东北']
    pie_labels = ['直接访问', '邮件营销', '搜索引擎', '社交媒体', '联盟广告']

    if chart_type == 'line':
        series_count = random.randint(1, 3)
        series = [{
            'name': ['新增用户', '活跃用户', '留存率'][i] if i < 3 else f'指标{i+1}',
            'type': 'line',
            'smooth': True,
            'data': [random.randint(50, 500) for _ in range(12)],
        } for i in range(series_count)]
        return {
            'chart_type': 'line',
            'title': title,
            'xAxis': {'type': 'category', 'data': months},
            'series': series,
        }

    elif chart_type == 'bar':
        cats = random.sample(categories, random.randint(3, 6))
        series = [{
            'name': title,
            'type': 'bar',
            'data': [random.randint(100, 1000) for _ in range(len(cats))],
        }]
        return {
            'chart_type': 'bar',
            'title': title,
            'xAxis': {'type': 'category', 'data': cats},
            'series': series,
        }

    elif chart_type == 'pie':
        labels = random.sample(pie_labels, random.randint(3, 5))
        return {
            'chart_type': 'pie',
            'title': title,
            'series': [{
                'type': 'pie',
                'radius': '60%',
                'data': [{'name': l, 'value': random.randint(100, 800)} for l in labels],
            }],
        }
