import json
from datetime import datetime, timedelta, timezone

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from data.models import DataSource
from sync.models import SyncTask, SyncTaskRun


class ExecutionTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.ds = DataSource.objects.create(
            name='Exec-Test-MySQL',
            type='MySQL',
            host='10.0.0.1',
            port=3306,
            database='test_db',
            username='root',
            password='secret',
            status='unknown',
        )

        cls.task = SyncTask.objects.create(
            name='Exec-Task-1',
            datasource=cls.ds,
            mode='full',
            target_table='exec_target',
            frequency='manual',
            status='enabled',
        )

        cls.other_task = SyncTask.objects.create(
            name='Exec-Task-2',
            datasource=cls.ds,
            mode='incremental',
            target_table='other_target',
            frequency='daily',
            status='enabled',
        )

        now = datetime.now(timezone.utc)
        today = now.date()

        cls.run_today_success = SyncTaskRun.objects.create(
            task=cls.task,
            status='success',
            started_at=now - timedelta(hours=2),
            finished_at=now - timedelta(hours=1, minutes=59),
            duration_seconds=60.0,
            rows_synced=1000,
        )

        cls.run_today_failed = SyncTaskRun.objects.create(
            task=cls.task,
            status='failed',
            started_at=now - timedelta(hours=1),
            finished_at=now - timedelta(minutes=59),
            duration_seconds=55.0,
            rows_synced=0,
            error_message='Connection timeout',
        )

        cls.run_older = SyncTaskRun.objects.create(
            task=cls.other_task,
            status='success',
            started_at=now - timedelta(days=3),
            finished_at=now - timedelta(days=3, hours=-1),
            duration_seconds=120.0,
            rows_synced=5000,
        )

        cls.run_running = SyncTaskRun.objects.create(
            task=cls.task,
            status='running',
            started_at=now - timedelta(minutes=30),
        )

        cls.list_url = reverse('execution-list')
        cls.stats_url = reverse('execution-stats')
        cls.trends_url = reverse('execution-trends')

    # ==================== List ====================

    def test_list_ok(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertIn('items', data)
        self.assertGreaterEqual(data['total'], 4)

    def test_list_filter_status(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.list_url, {'status': 'success'})
        self.assertEqual(resp.status_code, 200)
        items = resp.json()['data']['items']
        for item in items:
            self.assertEqual(item['status'], 'success')

    def test_list_filter_task_id(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.list_url, {'task_id': self.task.id})
        self.assertEqual(resp.status_code, 200)
        items = resp.json()['data']['items']
        self.assertGreaterEqual(len(items), 2)
        for item in items:
            self.assertEqual(item['task_id'], self.task.id)

    def test_list_filter_date_range(self):
        self.client.force_login(self.admin)
        today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
        resp = self.client.get(self.list_url, {
            'start_date': today,
            'end_date': today,
        })
        self.assertEqual(resp.status_code, 200)
        items = resp.json()['data']['items']
        self.assertGreaterEqual(len(items), 2)

    def test_list_search(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.list_url, {'search': 'Exec-Task-1'})
        self.assertEqual(resp.status_code, 200)
        items = resp.json()['data']['items']
        for item in items:
            self.assertEqual(item['task_name'], 'Exec-Task-1')

    def test_list_pagination(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.list_url, {'page': 1, 'page_size': 2})
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertLessEqual(len(data['items']), 2)
        self.assertEqual(data['page'], 1)
        self.assertEqual(data['page_size'], 2)

    # ==================== Stats ====================

    def test_stats_ok(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.stats_url)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertIn('today_total', data)
        self.assertIn('today_success', data)
        self.assertIn('today_failed', data)
        self.assertIn('success_rate', data)
        self.assertIn('avg_duration_seconds', data)
        self.assertIn('total_rows_synced', data)
        self.assertIn('recent_runs', data)
        self.assertIn('recent_failures', data)

    def test_stats_today_counts(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.stats_url)
        data = resp.json()['data']
        self.assertGreaterEqual(data['today_total'], 2)
        self.assertGreaterEqual(data['today_success'], 1)
        self.assertGreaterEqual(data['today_failed'], 1)

    # ==================== Trends ====================

    def test_trends_ok(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.trends_url, {'days': 7})
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertIn('items', data)
        self.assertEqual(len(data['items']), 7)
        self.assertEqual(data['days'], 7)

    def test_trends_has_dates(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.trends_url, {'days': 3})
        items = resp.json()['data']['items']
        self.assertEqual(len(items), 3)
        for item in items:
            self.assertIn('date', item)
            self.assertIn('total', item)
            self.assertIn('success', item)
            self.assertIn('failed', item)

    def test_trends_default_days(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.trends_url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['data']['days'], 7)

    # ==================== Permissions ====================

    def test_admin_can_access_all(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(self.list_url).status_code, 200)
        self.assertEqual(self.client.get(self.stats_url).status_code, 200)
        self.assertEqual(self.client.get(self.trends_url).status_code, 200)

    def test_developer_can_access_all(self):
        self.client.force_login(self.developer)
        self.assertEqual(self.client.get(self.list_url).status_code, 200)
        self.assertEqual(self.client.get(self.stats_url).status_code, 200)
        self.assertEqual(self.client.get(self.trends_url).status_code, 200)

    def test_viewer_can_access_all(self):
        self.client.force_login(self.viewer)
        self.assertEqual(self.client.get(self.list_url).status_code, 200)
        self.assertEqual(self.client.get(self.stats_url).status_code, 200)
        self.assertEqual(self.client.get(self.trends_url).status_code, 200)

    def test_no_permission_returns_403(self):
        resp = self.client.get(self.list_url, HTTP_X_ROLE='guest')
        self.assertEqual(resp.status_code, 403)

    def test_permission_denied_stats(self):
        resp = self.client.get(self.stats_url, HTTP_X_ROLE='guest')
        self.assertEqual(resp.status_code, 403)

    def test_permission_denied_trends(self):
        resp = self.client.get(self.trends_url, HTTP_X_ROLE='guest')
        self.assertEqual(resp.status_code, 403)
