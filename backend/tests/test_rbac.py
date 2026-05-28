"""RBAC permission tests — Django TestCase"""
import json
from unittest.mock import patch

from django.test import TestCase
from django.contrib.auth.models import User

from data.models import DataSource
from sync.models import SyncTask
from etl.models import ETLFlow


class RBACTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.ds = DataSource.objects.create(
            name='RBAC-DS', type='MySQL', host='10.0.0.1', port=3306,
            database='test', username='root', password='x',
        )

        cls.flow = ETLFlow.objects.create(
            name='RBAC-Flow', description='Test',
            canvas_json={
                'nodes': [
                    {'id': 'n1', 'type': 'source', 'position': {'x': 0, 'y': 0}, 'data': {'label': 'S'}},
                    {'id': 'n2', 'type': 'sink', 'position': {'x': 200, 'y': 0}, 'data': {'label': 'D'}},
                ],
                'edges': [{'id': 'e1', 'source': 'n1', 'target': 'n2'}],
            },
            status='draft',
        )

    def _create_task(self, status='enabled'):
        return SyncTask.objects.create(
            name='RBAC-Task', datasource=self.ds,
            mode='full', target_table='t',
            frequency='manual', status=status,
        )

    # ==================== admin bypass ====================

    def test_admin_can_etl_run(self):
        self.client.force_login(self.admin)
        resp = self.client.post(f'/api/v1/etl-flows/{self.flow.id}/run/')
        self.assertEqual(resp.status_code, 200)

    def test_admin_can_audit(self):
        self.client.force_login(self.admin)
        resp = self.client.get('/api/v1/audit-logs/')
        self.assertEqual(resp.status_code, 200)

    # ==================== viewer restrictions ====================

    def test_viewer_etl_run_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(f'/api/v1/etl-flows/{self.flow.id}/run/')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_cannot_create_datasource(self):
        self.client.force_login(self.viewer)
        resp = self.client.post('/api/v1/datasources/', data=json.dumps({
            'name': 'Test', 'type': 'MySQL', 'host': '10.0.0.1', 'port': 3306
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    # ==================== developer permissions ====================

    def test_developer_can_execute_sync(self):
        self.client.force_login(self.developer)
        task = self._create_task()
        resp = self.client.post(f'/api/v1/sync-tasks/', data=json.dumps({
            'name': 'Dev-Task', 'datasource_id': self.ds.id,
            'mode': 'full', 'target_table': 't2',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 201)
        task_id = resp.json()['data']['id']

        with patch('sync.views.async_sync_execute.delay'):
            resp = self.client.post(f'/api/v1/sync-tasks/{task_id}/execute/')
        self.assertEqual(resp.status_code, 200)

    # ==================== Unauthenticated — no default role ====================

    def test_unauthenticated_no_default_developer(self):
        resp = self.client.post('/api/v1/datasources/', data=json.dumps({
            'name': 'Evil', 'type': 'MySQL', 'host': '10.0.0.1', 'port': 3306
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_unauthenticated_sync_create_forbidden(self):
        resp = self.client.post('/api/v1/sync-tasks/', data=json.dumps({
            'name': 'Evil', 'datasource_id': self.ds.id,
            'mode': 'full', 'target_table': 't',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    # ==================== Fake X-Role header ignored ====================

    def test_fake_x_role_admin_ignored(self):
        resp = self.client.get('/api/v1/datasources/', HTTP_X_ROLE='admin')
        self.assertEqual(resp.status_code, 403)

    def test_fake_x_role_developer_ignored(self):
        resp = self.client.get('/api/v1/sync-tasks/', HTTP_X_ROLE='developer')
        self.assertEqual(resp.status_code, 403)

    # ==================== ETL view/edit ====================

    def test_etl_view_unauthenticated_forbidden(self):
        resp = self.client.get('/api/v1/etl-flows/')
        self.assertEqual(resp.status_code, 403)

    def test_etl_edit_unauthenticated_forbidden(self):
        resp = self.client.put(
            f'/api/v1/etl-flows/{self.flow.id}/',
            data=json.dumps({'name': 'Hacked'}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 403)

    def test_etl_validate_unauthenticated_forbidden(self):
        resp = self.client.post(f'/api/v1/etl-flows/{self.flow.id}/validate/')
        self.assertEqual(resp.status_code, 403)

    # ==================== Datasource test/health ====================

    def test_datasource_test_connection_unauthenticated_forbidden(self):
        resp = self.client.post(f'/api/v1/datasources/{self.ds.id}/test/')
        self.assertEqual(resp.status_code, 403)

    def test_datasource_health_unauthenticated_forbidden(self):
        resp = self.client.get('/api/v1/datasources/health/')
        self.assertEqual(resp.status_code, 403)

    # ==================== Announcements ====================

    def test_announcements_unauthenticated_forbidden(self):
        resp = self.client.get('/api/v1/announcements/')
        self.assertIn(resp.status_code, (401, 403, 404))

    # ==================== Execution ====================

    def test_execution_unauthenticated_forbidden(self):
        resp = self.client.get('/api/v1/executions/')
        self.assertEqual(resp.status_code, 403)

    # ==================== Viewer: view-only confirmation ====================

    def test_viewer_can_view_etl(self):
        self.client.force_login(self.viewer)
        resp = self.client.get('/api/v1/etl-flows/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_can_view_execution(self):
        self.client.force_login(self.viewer)
        resp = self.client.get('/api/v1/executions/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_cannot_edit_etl(self):
        self.client.force_login(self.viewer)
        resp = self.client.put(
            f'/api/v1/etl-flows/{self.flow.id}/',
            data=json.dumps({'name': 'X'}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 403)
