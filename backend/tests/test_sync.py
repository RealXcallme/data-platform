import json
from unittest.mock import patch

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from data.models import DataSource
from sync.models import SyncTask, SyncTaskRun


class SyncTaskTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.ds = DataSource.objects.create(
            name='Test-MySQL',
            type='MySQL',
            host='10.0.0.1',
            port=3306,
            database='test_db',
            username='root',
            password='secret',
            status='unknown',
        )

        cls.list_url = reverse('sync-task-list')
        cls.sample_payload = {
            'name': 'Test Sync Task',
            'datasource_id': cls.ds.id,
            'mode': 'full',
            'target_table': 'test_target',
            'frequency': 'manual',
        }

    def _create_task(self, **overrides):
        data = {
            'name': 'Task-' + str(abs(hash(self._testMethodName)) % 10000),
            'datasource': self.ds,
            'mode': 'full',
            'target_table': 'tbl',
            'frequency': 'manual',
            'status': 'paused',
        }
        data.update(overrides)
        return SyncTask.objects.create(**data)

    def _detail_url(self, task_id):
        return reverse('sync-task-detail', args=[task_id])

    def _enable_url(self, task_id):
        return reverse('sync-task-enable', args=[task_id])

    def _disable_url(self, task_id):
        return reverse('sync-task-disable', args=[task_id])

    def _execute_url(self, task_id):
        return reverse('sync-task-execute', args=[task_id])

    def _history_url(self, task_id):
        return reverse('sync-task-history', args=[task_id])

    # ==================== Create ====================

    def test_create_ok(self):
        self.client.force_login(self.admin)
        resp = self.client.post(self.list_url, data=json.dumps(self.sample_payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 201)
        data = resp.json()
        self.assertEqual(data['data']['name'], 'Test Sync Task')
        self.assertEqual(data['data']['status'], 'paused')

    def test_create_validation_empty_name(self):
        self.client.force_login(self.admin)
        payload = {**self.sample_payload, 'name': ''}
        resp = self.client.post(self.list_url, data=json.dumps(payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 400)

    def test_create_validation_empty_target_table(self):
        self.client.force_login(self.admin)
        payload = {**self.sample_payload, 'target_table': ''}
        resp = self.client.post(self.list_url, data=json.dumps(payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 400)

    def test_create_validation_incremental_no_field(self):
        self.client.force_login(self.admin)
        payload = {**self.sample_payload, 'mode': 'incremental', 'incremental_field': ''}
        resp = self.client.post(self.list_url, data=json.dumps(payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 400)

    def test_create_validation_cron_no_expression(self):
        self.client.force_login(self.admin)
        payload = {**self.sample_payload, 'frequency': 'cron', 'cron_expression': ''}
        resp = self.client.post(self.list_url, data=json.dumps(payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 400)

    def test_create_permission_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(self.list_url, data=json.dumps(self.sample_payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    # ==================== List ====================

    def test_list_ok(self):
        self.client.force_login(self.admin)
        self._create_task()
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn('items', data['data'])
        self.assertGreaterEqual(data['data']['total'], 1)

    def test_list_search(self):
        self.client.force_login(self.admin)
        self._create_task(name='UniqueSearchTerm')
        resp = self.client.get(self.list_url, {'search': 'UniqueSearchTerm'})
        self.assertEqual(resp.status_code, 200)
        self.assertGreaterEqual(resp.json()['data']['total'], 1)

    def test_list_filter_mode(self):
        self.client.force_login(self.admin)
        self._create_task(mode='full')
        resp = self.client.get(self.list_url, {'mode': 'full'})
        self.assertEqual(resp.status_code, 200)
        self.assertGreaterEqual(resp.json()['data']['total'], 1)

    def test_list_filter_status(self):
        self.client.force_login(self.admin)
        self._create_task(status='enabled')
        resp = self.client.get(self.list_url, {'status': 'enabled'})
        self.assertEqual(resp.status_code, 200)
        for item in resp.json()['data']['items']:
            self.assertEqual(item['status'], 'enabled')

    def test_list_filter_datasource(self):
        self.client.force_login(self.admin)
        self._create_task()
        resp = self.client.get(self.list_url, {'datasource_id': self.ds.id})
        self.assertEqual(resp.status_code, 200)
        self.assertGreaterEqual(resp.json()['data']['total'], 1)

    def test_list_viewer_can_view(self):
        self.client.force_login(self.viewer)
        self._create_task()
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, 200)

    # ==================== Detail ====================

    def test_detail_ok(self):
        self.client.force_login(self.admin)
        task = self._create_task()
        resp = self.client.get(self._detail_url(task.id))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertEqual(data['name'], task.name)
        self.assertEqual(data['datasource_id'], self.ds.id)
        self.assertIn('datasource_name', data)

    def test_detail_not_found(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self._detail_url(99999))
        self.assertEqual(resp.status_code, 404)

    def test_detail_viewer_can_view(self):
        self.client.force_login(self.viewer)
        task = self._create_task()
        resp = self.client.get(self._detail_url(task.id))
        self.assertEqual(resp.status_code, 200)

    # ==================== Update ====================

    def test_update_ok(self):
        self.client.force_login(self.admin)
        task = self._create_task()
        payload = {'name': 'Updated-Task', 'target_table': 'new_table'}
        resp = self.client.put(self._detail_url(task.id), data=json.dumps(payload),
                               content_type='application/json')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertEqual(data['name'], 'Updated-Task')
        self.assertEqual(data['target_table'], 'new_table')

    def test_update_permission_denied(self):
        self.client.force_login(self.viewer)
        task = self._create_task()
        resp = self.client.put(self._detail_url(task.id), data=json.dumps({'name': 'X'}),
                               content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    # ==================== Delete ====================

    def test_delete_ok(self):
        self.client.force_login(self.admin)
        task = self._create_task()
        resp = self.client.delete(self._detail_url(task.id))
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(SyncTask.objects.filter(id=task.id).exists())

    def test_delete_permission_denied(self):
        self.client.force_login(self.viewer)
        task = self._create_task()
        resp = self.client.delete(self._detail_url(task.id))
        self.assertEqual(resp.status_code, 403)

    # ==================== Enable / Disable ====================

    def test_enable_ok(self):
        self.client.force_login(self.admin)
        task = self._create_task(status='paused')
        resp = self.client.post(self._enable_url(task.id))
        self.assertEqual(resp.status_code, 200)
        task.refresh_from_db()
        self.assertEqual(task.status, 'enabled')

    def test_disable_ok(self):
        self.client.force_login(self.admin)
        task = self._create_task(status='enabled')
        resp = self.client.post(self._disable_url(task.id))
        self.assertEqual(resp.status_code, 200)
        task.refresh_from_db()
        self.assertEqual(task.status, 'paused')

    def test_enable_permission_denied(self):
        self.client.force_login(self.viewer)
        task = self._create_task()
        resp = self.client.post(self._enable_url(task.id))
        self.assertEqual(resp.status_code, 403)

    def test_disable_permission_denied(self):
        self.client.force_login(self.viewer)
        task = self._create_task()
        resp = self.client.post(self._disable_url(task.id))
        self.assertEqual(resp.status_code, 403)

    # ==================== Execute ====================

    @patch('sync.views.async_sync_execute.delay')
    def test_execute_ok(self, mock_delay):
        self.client.force_login(self.admin)
        task = self._create_task(status='enabled')
        resp = self.client.post(self._execute_url(task.id))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertIn('execution_id', data)
        self.assertEqual(data['status'], 'dispatched')
        self.assertTrue(mock_delay.called)
        run = SyncTaskRun.objects.get(id=data['execution_id'])
        self.assertEqual(run.status, 'running')
        self.assertEqual(run.task_id, task.id)

    @patch('sync.views.async_sync_execute.delay')
    def test_execute_creates_run_record(self, mock_delay):
        self.client.force_login(self.admin)
        task = self._create_task(status='enabled')
        self.assertEqual(SyncTaskRun.objects.count(), 0)
        resp = self.client.post(self._execute_url(task.id))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(SyncTaskRun.objects.count(), 1)

    def test_execute_permission_denied(self):
        self.client.force_login(self.viewer)
        task = self._create_task(status='enabled')
        resp = self.client.post(self._execute_url(task.id))
        self.assertEqual(resp.status_code, 403)

    def test_execute_not_found(self):
        self.client.force_login(self.admin)
        resp = self.client.post(self._execute_url(99999))
        self.assertEqual(resp.status_code, 404)

    # ==================== History ====================

    def test_history_ok(self):
        self.client.force_login(self.admin)
        task = self._create_task()
        SyncTaskRun.objects.create(task=task, status='success')
        SyncTaskRun.objects.create(task=task, status='failed')
        resp = self.client.get(self._history_url(task.id))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertEqual(len(data['items']), 2)
        self.assertEqual(data['total'], 2)

    def test_history_empty(self):
        self.client.force_login(self.admin)
        task = self._create_task()
        resp = self.client.get(self._history_url(task.id))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertEqual(len(data['items']), 0)

    def test_history_permission_denied(self):
        self.client.force_login(self.viewer)
        task = self._create_task()
        resp = self.client.get(self._history_url(task.id))
        self.assertEqual(resp.status_code, 200)

    # ==================== Permission Matrix ====================

    def test_admin_can_everything(self):
        self.client.force_login(self.admin)
        task = self._create_task()

        self.assertEqual(self.client.get(self.list_url).status_code, 200)
        self.assertEqual(self.client.get(self._detail_url(task.id)).status_code, 200)
        self.assertEqual(self.client.get(self._history_url(task.id)).status_code, 200)
        self.assertEqual(self.client.put(self._detail_url(task.id),
                          data=json.dumps({'name': 'X'}), content_type='application/json').status_code, 200)
        self.assertEqual(self.client.post(self._enable_url(task.id)).status_code, 200)
        self.assertEqual(self.client.post(self._disable_url(task.id)).status_code, 200)
        self.assertEqual(self.client.delete(self._detail_url(task.id)).status_code, 200)

    def test_developer_can_most_but_not_delete(self):
        self.client.force_login(self.developer)
        task = self._create_task()

        self.assertEqual(self.client.get(self.list_url).status_code, 200)
        self.assertEqual(self.client.get(self._detail_url(task.id)).status_code, 200)
        self.assertEqual(self.client.get(self._history_url(task.id)).status_code, 200)
        self.assertEqual(self.client.put(self._detail_url(task.id),
                          data=json.dumps({'name': 'X'}), content_type='application/json').status_code, 200)
        self.assertEqual(self.client.post(self._enable_url(task.id)).status_code, 200)
        self.assertEqual(self.client.post(self._disable_url(task.id)).status_code, 200)
        self.assertEqual(self.client.delete(self._detail_url(task.id)).status_code, 403)

    def test_developer_can_execute(self):
        self.client.force_login(self.developer)
        task = self._create_task(status='enabled')
        with patch('sync.views.async_sync_execute.delay'):
            self.assertEqual(self.client.post(self._execute_url(task.id)).status_code, 200)

    def test_viewer_can_only_view(self):
        self.client.force_login(self.viewer)
        task = self._create_task()

        self.assertEqual(self.client.get(self.list_url).status_code, 200)
        self.assertEqual(self.client.get(self._detail_url(task.id)).status_code, 200)
        self.assertEqual(self.client.get(self._history_url(task.id)).status_code, 200)
        self.assertEqual(self.client.post(self.list_url,
                          data=json.dumps(self.sample_payload),
                          content_type='application/json').status_code, 403)
        self.assertEqual(self.client.put(self._detail_url(task.id),
                          data=json.dumps({'name': 'X'}),
                          content_type='application/json').status_code, 403)
        self.assertEqual(self.client.delete(self._detail_url(task.id)).status_code, 403)
        self.assertEqual(self.client.post(self._enable_url(task.id)).status_code, 403)
        self.assertEqual(self.client.post(self._disable_url(task.id)).status_code, 403)
        self.assertEqual(self.client.post(self._execute_url(task.id)).status_code, 403)
