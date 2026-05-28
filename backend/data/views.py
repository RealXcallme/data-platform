# -*- coding: utf-8 -*-
"""
Data Module API Views - 数据模块API视图
处理数据导出、导入、版本管理、模板管理等功能的API端点
"""

from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
from datetime import datetime
import random
import string


def generate_id(prefix=''):
    """生成唯一ID"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.ascii_letters + string.digits, k=6))
    return f"{prefix}{timestamp}{random_str}"


def success_response(data=None, message='Success', code=200):
    """统一成功响应格式"""
    return JsonResponse({
        'code': code,
        'message': message,
        'data': data or {},
        'timestamp': datetime.now().isoformat()
    })


def error_response(message='Error', code=400, errors=None):
    """统一错误响应格式"""
    return JsonResponse({
        'code': code,
        'message': message,
        'errors': errors or [],
        'timestamp': datetime.now().isoformat()
    })


@method_decorator(csrf_exempt, name='dispatch')
class DataExportView(View):
    """数据导出API"""

    def post(self, request):
        """导出数据"""
        try:
            data = json.loads(request.body) if request.body else {}

            dataset_id = data.get('dataset_id')
            export_format = data.get('format', 'csv')

            if not dataset_id:
                return error_response('Missing required parameter: dataset_id', 400)

            # 生成下载URL
            export_id = generate_id('exp')
            download_url = f"/api/v1/data/download/{export_id}"

            return success_response({
                'export_id': export_id,
                'dataset_id': dataset_id,
                'format': export_format,
                'download_url': download_url,
                'status': 'queued'
            }, 'Export started successfully', 201)

        except Exception as e:
            return error_response(f'Export failed: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class DataImportUploadView(View):
    """数据导入上传API"""

    def post(self, request):
        """上传数据文件"""
        try:
            dataset_id = request.POST.get('dataset_id')
            uploaded_file = request.FILES.get('file')

            if not dataset_id or not uploaded_file:
                return error_response('Missing required parameters: dataset_id and file', 400)

            import_id = generate_id('imp')

            return success_response({
                'import_id': import_id,
                'dataset_id': dataset_id,
                'file_name': uploaded_file.name,
                'status': 'uploaded'
            }, 'File uploaded successfully', 201)

        except Exception as e:
            return error_response(f'Upload failed: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class DataImportResolveConflictsView(View):
    """数据导入冲突解决API"""

    def post(self, request):
        """解决导入冲突"""
        try:
            data = json.loads(request.body) if request.body else {}

            import_id = data.get('import_id')
            conflicts = data.get('conflicts', [])

            if not import_id:
                return error_response('Missing required parameter: import_id', 400)

            return success_response({
                'import_id': import_id,
                'resolved_count': len(conflicts),
                'status': 'resolved'
            }, 'Conflicts resolved successfully')

        except Exception as e:
            return error_response(f'Conflict resolution failed: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class VersionManagementView(View):
    """版本管理API"""

    def get(self, request, report_id):
        """获取版本列表"""
        try:
            versions = [
                {
                    'version_id': 'v001',
                    'report_id': report_id,
                    'version_number': 1,
                    'created_by': 'admin',
                    'created_at': '2024-01-15T10:30:00Z',
                    'changes': 'Initial version'
                },
                {
                    'version_id': 'v002',
                    'report_id': report_id,
                    'version_number': 2,
                    'created_by': 'user1',
                    'created_at': '2024-01-16T14:20:00Z',
                    'changes': 'Updated metrics'
                }
            ]

            return success_response({
                'report_id': report_id,
                'versions': versions,
                'total': len(versions)
            }, 'Versions retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get versions: {str(e)}', 500)

    def post(self, request, report_id):
        """回滚到指定版本"""
        try:
            data = json.loads(request.body) if request.body else {}
            version_id = data.get('version_id')

            if not version_id:
                return error_response('Missing required parameter: version_id', 400)

            new_version_id = generate_id('ver')

            return success_response({
                'report_id': report_id,
                'rolled_back_from': version_id,
                'new_version_id': new_version_id,
                'status': 'completed'
            }, 'Rolled back successfully')

        except Exception as e:
            return error_response(f'Rollback failed: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class TemplateLibraryView(View):
    """模板库API"""

    def get(self, request):
        """获取模板库"""
        try:
            category = request.GET.get('category')
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))

            templates = [
                {
                    'template_id': 'tpl001',
                    'name': 'Data Quality Dashboard',
                    'category': 'dashboard',
                    'created_by': 'admin',
                    'created_at': '2024-01-01T00:00:00Z'
                },
                {
                    'template_id': 'tpl002',
                    'name': 'Sales Report',
                    'category': 'report',
                    'created_by': 'user1',
                    'created_at': '2024-01-10T10:00:00Z'
                }
            ]

            return success_response({
                'templates': templates,
                'total': len(templates),
                'page': page,
                'page_size': page_size
            }, 'Templates retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get templates: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class ApplyTemplateView(View):
    """应用模板API"""

    def post(self, request):
        """应用模板到数据集"""
        try:
            data = json.loads(request.body) if request.body else {}

            dataset_id = data.get('dataset_id')
            template_id = data.get('template_id')

            if not dataset_id or not template_id:
                return error_response('Missing required parameters: dataset_id and template_id', 400)

            applied_fields = ['field1', 'field2', 'field3']

            return success_response({
                'dataset_id': dataset_id,
                'template_id': template_id,
                'applied_fields': applied_fields,
                'status': 'applied'
            }, 'Template applied successfully')

        except Exception as e:
            return error_response(f'Failed to apply template: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class CustomTemplatesView(View):
    """自定义模板API"""

    def get(self, request):
        """获取自定义模板"""
        try:
            user_id = request.GET.get('user_id')

            custom_templates = [
                {
                    'template_id': 'ctpl001',
                    'name': 'My Custom Dashboard',
                    'is_custom': True,
                    'created_by': user_id if user_id else 'admin',
                    'created_at': '2024-01-20T15:00:00Z'
                }
            ]

            return success_response({
                'templates': custom_templates,
                'total': len(custom_templates)
            }, 'Custom templates retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get custom templates: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class DatasetPreviewView(View):
    """数据集预览API"""

    def get(self, request, dataset_id):
        """预览数据集"""
        try:
            limit = int(request.GET.get('limit', 100))

            # 模拟数据预览
            rows = [
                {'id': 1, 'name': 'Row 1', 'value': 100},
                {'id': 2, 'name': 'Row 2', 'value': 200}
            ]

            columns = [
                {'name': 'id', 'type': 'integer'},
                {'name': 'name', 'type': 'string'},
                {'name': 'value', 'type': 'number'}
            ]

            return success_response({
                'dataset_id': dataset_id,
                'rows': rows[:limit],
                'columns': columns,
                'total_rows': 1000,
                'limit': limit
            }, 'Dataset preview retrieved successfully')

        except Exception as e:
            return error_response(f'Failed to get dataset preview: {str(e)}', 500)
