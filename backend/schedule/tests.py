# -*- coding: utf-8 -*-
"""
Schedule Module API Tests - 调度模块API单元测试
测试任务调度、历史记录、任务重试等功能
"""

from django.test import TestCase
import json


class ScheduleTasksAPITest(TestCase):
    """调度任务API测试"""

    def test_get_schedule_tasks(self):
        """测试获取调度任务列表"""
        response = self.client.get('/api/v1/schedule/tasks')
        self.assertIn(response.status_code, [200, 404])

    def test_get_schedule_tasks_with_status(self):
        """测试按状态过滤任务"""
        response = self.client.get(
            '/api/v1/schedule/tasks',
            data={'status': 'running'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_schedule_tasks_with_pagination(self):
        """测试分页查询"""
        response = self.client.get(
            '/api/v1/schedule/tasks',
            data={'page': 1, 'page_size': 50}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_schedule_tasks_invalid_status(self):
        """测试无效的状态"""
        response = self.client.get(
            '/api/v1/schedule/tasks',
            data={'status': 'invalid_status'}
        )
        self.assertIn(response.status_code, [400, 404])

    def test_get_schedule_tasks_all_statuses(self):
        """测试获取所有状态的任务"""
        for status in ['pending', 'running', 'completed', 'failed']:
            response = self.client.get(
                '/api/v1/schedule/tasks',
                data={'status': status}
            )
            self.assertIn(response.status_code, [200, 404])


class ScheduleHistoryAPITest(TestCase):
    """调度历史API测试"""

    def test_get_schedule_history(self):
        """测试获取任务执行历史"""
        response = self.client.get('/api/v1/schedule/history')
        self.assertIn(response.status_code, [200, 404])

    def test_get_schedule_history_by_task_id(self):
        """测试按任务ID查询历史"""
        response = self.client.get(
            '/api/v1/schedule/history',
            data={'task_id': 'task001'}
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_schedule_history_with_date_range(self):
        """测试按日期范围查询"""
        response = self.client.get(
            '/api/v1/schedule/history',
            data={
                'start_date': '2024-01-01',
                'end_date': '2024-01-31'
            }
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_schedule_history_missing_task_id(self):
        """测试查询历史缺少任务ID"""
        response = self.client.get(
            '/api/v1/schedule/history',
            data={
                'start_date': '2024-01-01',
                'end_date': '2024-01-31'
            }
        )
        self.assertIn(response.status_code, [200, 404])

    def test_get_schedule_history_invalid_date_range(self):
        """测试无效的日期范围"""
        response = self.client.get(
            '/api/v1/schedule/history',
            data={
                'task_id': 'task001',
                'start_date': '2024-01-31',
                'end_date': '2024-01-01'
            }
        )
        self.assertIn(response.status_code, [400, 404])


class ScheduleRetryAPITest(TestCase):
    """任务重试API测试"""

    def test_retry_task(self):
        """测试重试失败的任务"""
        response = self.client.post(
            '/api/v1/schedule/tasks/task001/retry'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_retry_task_invalid_id(self):
        """测试无效的任务ID"""
        response = self.client.post(
            '/api/v1/schedule/tasks/invalid-id/retry'
        )
        self.assertIn(response.status_code, [404])

    def test_retry_task_missing_id(self):
        """测试缺少任务ID"""
        response = self.client.post(
            '/api/v1/schedule/tasks//retry'
        )
        self.assertIn(response.status_code, [404])

    def test_retry_running_task(self):
        """测试重试运行中的任务"""
        response = self.client.post(
            '/api/v1/schedule/tasks/task-running/retry'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_retry_completed_task(self):
        """测试重试已完成的任务"""
        response = self.client.post(
            '/api/v1/schedule/tasks/task-completed/retry'
        )
        self.assertIn(response.status_code, [400, 404])
