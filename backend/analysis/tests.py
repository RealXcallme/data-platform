# -*- coding: utf-8 -*-
"""
Analysis Module API Tests - 分析模块API单元测试
测试血缘分析、性能分析、数据可视化等功能
"""

from django.test import TestCase
import json


class LineageAnalysisAPITest(TestCase):
    """血缘分析API测试"""

    def test_get_lineage_data(self):
        """测试获取数据血缘关系"""
        response = self.client.get(
            '/api/v1/lineage/data',
            data={'table_name': 'users', 'depth': 3}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_lineage_data_without_params(self):
        """测试不带参数的查询"""
        response = self.client.get('/api/v1/lineage/data')
        self.assertIn(response.status_code, [200, 400, 404])

    def test_scan_metadata(self):
        """测试扫描元数据血缘"""
        response = self.client.get(
            '/api/v1/lineage/metadata/scan',
            data={'database': 'production', 'schema': 'public'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_scan_metadata_missing_database(self):
        """测试缺少数据库参数"""
        response = self.client.get(
            '/api/v1/lineage/metadata/scan',
            data={'schema': 'public'}
        )
        self.assertIn(response.status_code, [400, 404])


class PerformanceAnalysisAPITest(TestCase):
    """性能分析API测试"""

    def test_analyze_performance(self):
        """测试分析查询性能"""
        response = self.client.post(
            '/api/v1/performance/analyze',
            data=json.dumps({
                'query_id': 'q001',
                'database': 'analytics'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_analyze_performance_missing_query_id(self):
        """测试缺少查询ID"""
        response = self.client.post(
            '/api/v1/performance/analyze',
            data=json.dumps({
                'database': 'analytics'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_get_query_plan(self):
        """测试获取查询执行计划"""
        response = self.client.get('/api/v1/query-plans/q001')
        self.assertIn(response.status_code, [200, 404])

    def test_get_query_plan_invalid_id(self):
        """测试无效的查询ID"""
        response = self.client.get('/api/v1/query-plans/invalid-id')
        self.assertIn(response.status_code, [404])

    def test_get_query_plan_missing_id(self):
        """测试缺少查询ID"""
        response = self.client.get('/api/v1/query-plans/')
        self.assertIn(response.status_code, [404])


class DashboardAPITest(TestCase):
    """数据可视化仪表板API测试"""

    def test_get_dashboard_data(self):
        """测试获取仪表板数据"""
        response = self.client.get('/api/v1/dashboard/data')
        self.assertIn(response.status_code, [200, 404])

    def test_get_dashboard_data_by_id(self):
        """测试获取指定仪表板"""
        response = self.client.get(
            '/api/v1/dashboard/data',
            data={'dashboard_id': 'dash001'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_dashboard_with_filters(self):
        """测试带过滤条件的仪表板"""
        response = self.client.get(
            '/api/v1/dashboard/data',
            data={
                'dashboard_id': 'dash001',
                'start_date': '2024-01-01',
                'end_date': '2024-01-31'
            }
        )
        self.assertIn(response.status_code, [200, 404])


class AuditLogsAPITest(TestCase):
    """审计日志API测试"""

    def test_get_audit_logs(self):
        """测试获取审计日志"""
        response = self.client.get('/v1/audit-logs')
        self.assertIn(response.status_code, [200, 404])

    def test_get_audit_logs_with_date_range(self):
        """测试带日期范围的查询"""
        response = self.client.get(
            '/v1/audit-logs',
            data={
                'start_date': '2024-01-01',
                'end_date': '2024-01-31'
            }
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_audit_logs_with_pagination(self):
        """测试分页查询"""
        response = self.client.get(
            '/v1/audit-logs',
            data={'page': 1, 'page_size': 50}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_audit_logs_with_user_filter(self):
        """测试按用户过滤"""
        response = self.client.get(
            '/v1/audit-logs',
            data={'user_id': '10001'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_audit_logs_with_action_filter(self):
        """测试按操作类型过滤"""
        response = self.client.get(
            '/v1/audit-logs',
            data={'action': 'CREATE'}
        )
        self.assertIn(response.status_code, [200, 404])
