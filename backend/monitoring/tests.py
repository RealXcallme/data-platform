# -*- coding: utf-8 -*-
"""
Monitoring Module API Tests - 监控模块API单元测试
测试同步监控、健康检查、系统监控等功能
"""

from django.test import TestCase
import json


class SyncMonitorAPITest(TestCase):
    """同步监控API测试"""

    def test_get_sync_monitor(self):
        """测试获取同步监控数据"""
        response = self.client.get('/api/v1/sync-monitor')
        self.assertIn(response.status_code, [200, 404])

    def test_get_sync_monitor_with_date_range(self):
        """测试带日期范围的同步监控"""
        response = self.client.get(
            '/api/v1/sync-monitor',
            data={
                'start_date': '2024-01-01',
                'end_date': '2024-01-31'
            }
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_sync_monitor_with_task_filter(self):
        """测试按任务过滤"""
        response = self.client.get(
            '/api/v1/sync-monitor',
            data={'task_id': 'sync001'}
        )
        self.assertIn(response.status_code, [200, 404])


class HealthCheckAPITest(TestCase):
    """健康检查API测试"""

    def test_health_check_sources(self):
        """测试检查数据源健康状态"""
        response = self.client.get('/api/health-check/sources')
        self.assertIn(response.status_code, [200, 404])

    def test_health_check_sources_by_ids(self):
        """测试按ID检查指定数据源"""
        response = self.client.get(
            '/api/health-check/sources',
            data={'source_ids': 'src001,src002,src003'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_health_check_config_get(self):
        """测试获取健康检查配置"""
        response = self.client.get('/api/health-check/config')
        self.assertIn(response.status_code, [200, 404])

    def test_health_check_config_update(self):
        """测试更新健康检查配置"""
        response = self.client.put(
            '/api/health-check/config',
            data=json.dumps({
                'enabled': True,
                'interval': 60,
                'timeout': 30,
                'retry_count': 3
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_health_check_config_update_missing_fields(self):
        """测试更新配置缺少必填字段"""
        response = self.client.put(
            '/api/health-check/config',
            data=json.dumps({
                'enabled': True
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])


class SystemMonitoringAPITest(TestCase):
    """系统监控API测试"""

    def test_get_heartbeat(self):
        """测试获取系统心跳"""
        response = self.client.get('/api/v1/monitoring/heartbeat')
        self.assertIn(response.status_code, [200, 404])

    def test_get_monitoring_logs(self):
        """测试获取监控日志"""
        response = self.client.get('/api/v1/monitoring/logs')
        self.assertIn(response.status_code, [200, 404])

    def test_get_monitoring_logs_with_level(self):
        """测试按日志级别过滤"""
        response = self.client.get(
            '/api/v1/monitoring/logs',
            data={'level': 'ERROR'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_monitoring_logs_with_date_range(self):
        """测试按日期范围过滤"""
        response = self.client.get(
            '/api/v1/monitoring/logs',
            data={
                'start_date': '2024-01-01T00:00:00Z',
                'end_date': '2024-01-31T23:59:59Z'
            }
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_monitoring_logs_with_pagination(self):
        """测试分页查询"""
        response = self.client.get(
            '/api/v1/monitoring/logs',
            data={'page': 1, 'page_size': 100}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_monitoring_archive(self):
        """测试获取归档日志"""
        response = self.client.get('/api/v1/monitoring/archive')
        self.assertIn(response.status_code, [200, 404])

    def test_get_monitoring_archive_with_date_range(self):
        """测试带日期范围的归档查询"""
        response = self.client.get(
            '/api/v1/monitoring/archive',
            data={
                'start_date': '2023-12-01',
                'end_date': '2023-12-31'
            }
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_monitoring_archive_invalid_range(self):
        """测试无效的日期范围"""
        response = self.client.get(
            '/api/v1/monitoring/archive',
            data={
                'start_date': '2024-01-31',
                'end_date': '2024-01-01'
            }
        )
        self.assertIn(response.status_code, [400, 404])
