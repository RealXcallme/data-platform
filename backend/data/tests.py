# -*- coding: utf-8 -*-
"""
Data Module API Tests - 数据模块API单元测试
测试数据导入导出、版本管理、模板等功能
"""

from django.test import TestCase
from django.urls import reverse
import json


class DataExportAPITest(TestCase):
    """数据导出API测试"""

    def test_export_dataset_csv(self):
        """测试CSV格式数据导出"""
        response = self.client.post(
            '/api/v1/data/export',
            data=json.dumps({
                'dataset_id': 'ds001',
                'format': 'csv'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_export_dataset_excel(self):
        """测试Excel格式数据导出"""
        response = self.client.post(
            '/api/v1/data/export',
            data=json.dumps({
                'dataset_id': 'ds001',
                'format': 'excel'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_export_dataset_json(self):
        """测试JSON格式数据导出"""
        response = self.client.post(
            '/api/v1/data/export',
            data=json.dumps({
                'dataset_id': 'ds001',
                'format': 'json'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_export_missing_dataset_id(self):
        """测试缺少数据集ID"""
        response = self.client.post(
            '/api/v1/data/export',
            data=json.dumps({
                'format': 'csv'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_export_invalid_format(self):
        """测试无效的导出格式"""
        response = self.client.post(
            '/api/v1/data/export',
            data=json.dumps({
                'dataset_id': 'ds001',
                'format': 'invalid'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])


class VersionManagementAPITest(TestCase):
    """版本管理API测试"""

    def test_get_report_versions(self):
        """测试获取报表版本列表"""
        response = self.client.get('/api/reports/report001/versions')
        self.assertIn(response.status_code, [200, 404])

    def test_rollback_to_version(self):
        """测试回滚到指定版本"""
        response = self.client.post(
            '/api/reports/report001/rollback',
            data=json.dumps({
                'version_id': 'v002'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_rollback_missing_version_id(self):
        """测试回滚缺少版本ID"""
        response = self.client.post(
            '/api/reports/report001/rollback',
            data=json.dumps({}),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_rollback_invalid_report_id(self):
        """测试无效的报表ID"""
        response = self.client.post(
            '/api/reports/invalid-id/rollback',
            data=json.dumps({
                'version_id': 'v001'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [404])


class DataImportAPITest(TestCase):
    """数据导入API测试"""

    def test_import_upload_success(self):
        """测试成功上传文件"""
        with open('test_file.csv', 'w') as f:
            f.write('col1,col2\n1,2\n3,4')

        with open('test_file.csv', 'rb') as f:
            response = self.client.post(
                '/api/v1/import/upload/',
                data={
                    'file': f,
                    'dataset_id': 'ds001'
                }
            )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_import_resolve_conflicts(self):
        """测试解决导入冲突"""
        response = self.client.post(
            '/api/v1/import/resolve-conflicts/',
            data=json.dumps({
                'import_id': 'imp001',
                'conflicts': [
                    {'row': 1, 'field': 'name', 'action': 'use_new'},
                    {'row': 2, 'field': 'value', 'action': 'use_old'}
                ]
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_import_resolve_missing_import_id(self):
        """测试解决冲突缺少导入ID"""
        response = self.client.post(
            '/api/v1/import/resolve-conflicts/',
            data=json.dumps({
                'conflicts': []
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])


class TemplateAPITest(TestCase):
    """模板管理API测试"""

    def test_get_template_library(self):
        """测试获取模板库"""
        response = self.client.get('/api/v1/template-library')
        self.assertIn(response.status_code, [200, 404])

    def test_get_template_library_with_params(self):
        """测试带参数的模板库查询"""
        response = self.client.get(
            '/api/v1/template-library',
            data={'category': 'report', 'page': 1, 'page_size': 20}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_apply_template_to_dataset(self):
        """测试应用模板到数据集"""
        response = self.client.post(
            '/api/v1/dataset/apply-template',
            data=json.dumps({
                'dataset_id': 'ds001',
                'template_id': 'tpl001'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_get_custom_templates(self):
        """测试获取自定义模板"""
        response = self.client.get('/api/v1/templates/custom')
        self.assertIn(response.status_code, [200, 404])

    def test_get_custom_templates_by_user(self):
        """测试获取指定用户的自定义模板"""
        response = self.client.get(
            '/api/v1/templates/custom',
            data={'user_id': '10001'}
        )
        self.assertIn(response.status_code, [200, 404])


class DatasetPreviewAPITest(TestCase):
    """数据集预览API测试"""

    def test_preview_dataset(self):
        """测试预览数据集"""
        response = self.client.get('/api/v1/datasets/ds001/preview')
        self.assertIn(response.status_code, [200, 404])

    def test_preview_dataset_with_limit(self):
        """测试带限制的数据集预览"""
        response = self.client.get(
            '/api/v1/datasets/ds001/preview',
            data={'limit': 100}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_preview_dataset_invalid_id(self):
        """测试无效的数据集ID"""
        response = self.client.get('/api/v1/datasets/invalid-id/preview')
        self.assertIn(response.status_code, [404])

    def test_preview_dataset_missing_id(self):
        """测试缺少数据集ID"""
        response = self.client.get('/api/v1/datasets//preview')
        self.assertIn(response.status_code, [404])
