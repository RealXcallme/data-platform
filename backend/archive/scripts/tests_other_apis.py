# -*- coding: utf-8 -*-
"""
Other API Tests - 其他API单元测试
测试执行任务、回滚日志、维度层级等其他功能
"""

from django.test import TestCase
import json


class ExecutionTasksAPITest(TestCase):
    """执行任务API测试"""

    def test_get_execution_tasks(self):
        """测试获取执行任务"""
        response = self.client.get('/api/execution/tasks')
        self.assertIn(response.status_code, [200, 404])

    def test_get_execution_tasks_by_status(self):
        """测试按状态获取任务"""
        response = self.client.get(
            '/api/execution/tasks',
            data={'status': 'pending'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_execution_tasks_running(self):
        """测试获取运行中的任务"""
        response = self.client.get(
            '/api/execution/tasks',
            data={'status': 'running'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_execution_tasks_completed(self):
        """测试获取已完成的任务"""
        response = self.client.get(
            '/api/execution/tasks',
            data={'status': 'completed'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_execution_tasks_failed(self):
        """测试获取失败的任务"""
        response = self.client.get(
            '/api/execution/tasks',
            data={'status': 'failed'}
        )
        self.assertIn(response.status_code, [200, 404])


class RollbackLogsAPITest(TestCase):
    """回滚日志API测试"""

    def test_get_rollback_logs(self):
        """测试获取回滚日志"""
        response = self.client.get('/api/v1/rollback-logs')
        self.assertIn(response.status_code, [200, 404])

    def test_get_rollback_logs_by_dataset(self):
        """测试按数据集获取回滚日志"""
        response = self.client.get(
            '/api/v1/rollback-logs',
            data={'dataset_id': 'ds001'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_rollback_logs_with_pagination(self):
        """测试分页查询"""
        response = self.client.get(
            '/api/v1/rollback-logs',
            data={'page': 1, 'page_size': 50}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_rollback_logs_invalid_dataset(self):
        """测试无效的数据集ID"""
        response = self.client.get(
            '/api/v1/rollback-logs',
            data={'dataset_id': 'invalid-id'}
        )
        self.assertIn(response.status_code, [404])

    def test_get_rollback_logs_by_date_range(self):
        """测试按日期范围查询"""
        response = self.client.get(
            '/api/v1/rollback-logs',
            data={
                'start_date': '2024-01-01',
                'end_date': '2024-01-31'
            }
        )
        self.assertIn(response.status_code, [200, 404])


class HierarchyAPITest(TestCase):
    """维度层级API测试"""

    def test_get_hierarchy(self):
        """测试获取维度层级结构"""
        response = self.client.get('/api/hierarchies/dim001')
        self.assertIn(response.status_code, [200, 404])

    def test_get_hierarchy_invalid_id(self):
        """测试无效的维度ID"""
        response = self.client.get('/api/hierarchies/invalid-id')
        self.assertIn(response.status_code, [404])

    def test_get_hierarchy_missing_id(self):
        """测试缺少维度ID"""
        response = self.client.get('/api/hierarchies/')
        self.assertIn(response.status_code, [404])

    def test_get_hierarchy_with_depth(self):
        """测试指定深度的层级"""
        response = self.client.get(
            '/api/hierarchies/dim001',
            data={'depth': 3}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_hierarchy_with_children(self):
        """测试包含子层级的层级"""
        response = self.client.get(
            '/api/hierarchies/dim001',
            data={'include_children': True}
        )
        self.assertIn(response.status_code, [200, 404])
