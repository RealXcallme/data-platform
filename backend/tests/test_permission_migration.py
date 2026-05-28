"""Phase 4 migration tests — collaboration / audit / etl run views."""
import json

from django.test import TestCase
from django.contrib.auth.models import User

from data.models import DataSource
from etl.models import ETLFlow, ETLFlowRun
from collaboration.models import Workspace, WorkspaceMember, Comment
from sync.models import SyncTask


class CollaborationPermissionTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.ds = DataSource.objects.create(
            name='TestDS', type='MySQL', host='10.0.0.1', port=3306,
            database='test', username='root', password='x',
        )

        cls.ws = Workspace.objects.create(
            name='TestWS', description='Test', created_by='admin',
        )
        WorkspaceMember.objects.create(workspace=cls.ws, username='admin', role='owner')

    def _task_payload(self):
        return {'title': 'TestTask', 'status': 'todo', 'priority': 'medium'}

    def _comment_payload(self):
        return {'content': 'Test comment', 'resource_type': 'task', 'resource_id': 1}

    # ==================== admin: full access ====================

    def test_admin_workspace_list(self):
        self.client.force_login(self.admin)
        resp = self.client.get('/api/v1/workspaces/')
        self.assertEqual(resp.status_code, 200)

    def test_admin_workspace_create(self):
        self.client.force_login(self.admin)
        resp = self.client.post('/api/v1/workspaces/', data=json.dumps({
            'name': 'AdminWS', 'description': 'test',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 201)

    def test_admin_workspace_delete(self):
        self.client.force_login(self.admin)
        ws = Workspace.objects.create(name='DelWS', created_by='admin')
        resp = self.client.delete(f'/api/v1/workspaces/{ws.id}/')
        self.assertEqual(resp.status_code, 200)

    def test_admin_task_create(self):
        self.client.force_login(self.admin)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/tasks/',
                                data=json.dumps(self._task_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_admin_task_delete(self):
        from collaboration.models import CollaborationTask
        self.client.force_login(self.admin)
        task = CollaborationTask.objects.create(
            workspace=self.ws, title='ToDelete', status='todo', priority='medium',
        )
        resp = self.client.delete(f'/api/v1/workspaces/{self.ws.id}/tasks/{task.id}/')
        self.assertIn(resp.status_code, (200, 201))

    def test_admin_member_add(self):
        self.client.force_login(self.admin)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/members/',
                                data=json.dumps({'username': 'dev', 'role': 'member'}),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_admin_member_delete(self):
        self.client.force_login(self.admin)
        member = WorkspaceMember.objects.create(workspace=self.ws, username='tmp', role='member')
        resp = self.client.delete(f'/api/v1/workspaces/{self.ws.id}/members/{member.id}/')
        self.assertIn(resp.status_code, (200, 201))

    def test_admin_resource_share(self):
        self.client.force_login(self.admin)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/resources/',
                                data=json.dumps({
                                    'resource_type': 'dashboard', 'resource_id': 1,
                                    'resource_name': 'TestDashboard',
                                }), content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_admin_resource_delete(self):
        from collaboration.models import SharedResource
        self.client.force_login(self.admin)
        r = SharedResource.objects.create(
            workspace=self.ws, resource_type='dashboard', resource_id=1,
            resource_name='TempRes', shared_by='admin',
        )
        resp = self.client.delete(f'/api/v1/workspaces/{self.ws.id}/resources/{r.id}/')
        self.assertIn(resp.status_code, (200, 201))

    def test_admin_comment_create(self):
        self.client.force_login(self.admin)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/comments/',
                                data=json.dumps(self._comment_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    # ==================== developer: no delete ====================

    def test_developer_workspace_list(self):
        self.client.force_login(self.developer)
        resp = self.client.get('/api/v1/workspaces/')
        self.assertEqual(resp.status_code, 200)

    def test_developer_workspace_create(self):
        self.client.force_login(self.developer)
        resp = self.client.post('/api/v1/workspaces/', data=json.dumps({
            'name': 'DevWS', 'description': 'test',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 201)

    def test_developer_workspace_delete_forbidden(self):
        self.client.force_login(self.developer)
        ws = Workspace.objects.create(name='DevDel', created_by='admin')
        resp = self.client.delete(f'/api/v1/workspaces/{ws.id}/')
        self.assertEqual(resp.status_code, 403)

    def test_developer_task_create(self):
        self.client.force_login(self.developer)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/tasks/',
                                data=json.dumps(self._task_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_developer_comment_create(self):
        self.client.force_login(self.developer)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/comments/',
                                data=json.dumps(self._comment_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_developer_member_add(self):
        self.client.force_login(self.developer)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/members/',
                                data=json.dumps({'username': 'newuser', 'role': 'member'}),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    # ==================== viewer: view + comment only ====================

    def test_viewer_workspace_list(self):
        self.client.force_login(self.viewer)
        resp = self.client.get('/api/v1/workspaces/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_workspace_create_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.post('/api/v1/workspaces/', data=json.dumps({
            'name': 'ViewWS', 'description': 'test',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_workspace_update_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.put(f'/api/v1/workspaces/{self.ws.id}/', data=json.dumps({
            'name': 'Renamed', 'description': 'x',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_workspace_delete_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.delete(f'/api/v1/workspaces/{self.ws.id}/')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_task_create_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/tasks/',
                                data=json.dumps(self._task_payload()),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_member_add_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/members/',
                                data=json.dumps({'username': 'x', 'role': 'member'}),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_resource_share_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/resources/',
                                data=json.dumps({
                                    'resource_type': 'dashboard', 'resource_id': 1,
                                    'resource_name': 'Test',
                                }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_comment_create_allowed(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(f'/api/v1/workspaces/{self.ws.id}/comments/',
                                data=json.dumps(self._comment_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_viewer_task_list(self):
        self.client.force_login(self.viewer)
        resp = self.client.get(f'/api/v1/workspaces/{self.ws.id}/tasks/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_member_list(self):
        self.client.force_login(self.viewer)
        resp = self.client.get(f'/api/v1/workspaces/{self.ws.id}/members/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_comment_list(self):
        self.client.force_login(self.viewer)
        resp = self.client.get(f'/api/v1/workspaces/{self.ws.id}/comments/')
        self.assertEqual(resp.status_code, 200)

    # ==================== anonymous ====================

    def test_anonymous_workspace_list_forbidden(self):
        resp = self.client.get('/api/v1/workspaces/')
        self.assertEqual(resp.status_code, 403)

    def test_anonymous_workspace_create_forbidden(self):
        resp = self.client.post('/api/v1/workspaces/', data=json.dumps({
            'name': 'Hack', 'description': 'evil',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)


class AuditPermissionTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

    def test_admin_audit_view(self):
        self.client.force_login(self.admin)
        resp = self.client.get('/api/v1/audit-logs/')
        self.assertEqual(resp.status_code, 200)

    def test_developer_audit_view(self):
        self.client.force_login(self.developer)
        resp = self.client.get('/api/v1/audit-logs/')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_audit_view(self):
        self.client.force_login(self.viewer)
        resp = self.client.get('/api/v1/audit-logs/')
        self.assertEqual(resp.status_code, 403)

    def test_anonymous_audit_view_forbidden(self):
        resp = self.client.get('/api/v1/audit-logs/')
        self.assertEqual(resp.status_code, 403)


class ETLRunPermissionTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.ds = DataSource.objects.create(
            name='ETLRunDS', type='MySQL', host='10.0.0.1', port=3306,
            database='test', username='root', password='x',
        )

        cls.flow = ETLFlow.objects.create(
            name='ETLRunTest', description='Test',
            canvas_json={
                'nodes': [
                    {'id': 'n1', 'type': 'source', 'position': {'x': 0, 'y': 0}, 'data': {'label': 'S'}},
                    {'id': 'n2', 'type': 'sink', 'position': {'x': 200, 'y': 0}, 'data': {'label': 'D'}},
                ],
                'edges': [{'id': 'e1', 'source': 'n1', 'target': 'n2'}],
            },
            status='draft',
        )

        cls.etl_run = ETLFlowRun.objects.create(
            flow=cls.flow,
            snapshot_json={'nodes': [], 'edges': []},
            status='success',
            trigger_mode='manual',
            total_nodes=2,
        )

    def test_admin_etl_run(self):
        self.client.force_login(self.admin)
        resp = self.client.post(f'/api/v1/etl-flows/{self.flow.id}/run/')
        self.assertEqual(resp.status_code, 200)

    def test_developer_etl_run(self):
        self.client.force_login(self.developer)
        resp = self.client.post(f'/api/v1/etl-flows/{self.flow.id}/run/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_etl_run_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(f'/api/v1/etl-flows/{self.flow.id}/run/')
        self.assertEqual(resp.status_code, 403)

    def test_anonymous_etl_run_forbidden(self):
        resp = self.client.post(f'/api/v1/etl-flows/{self.flow.id}/run/')
        self.assertEqual(resp.status_code, 403)

    def test_admin_etl_run_list(self):
        self.client.force_login(self.admin)
        resp = self.client.get(f'/api/v1/etl-flows/{self.flow.id}/runs/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_etl_run_list(self):
        self.client.force_login(self.viewer)
        resp = self.client.get(f'/api/v1/etl-flows/{self.flow.id}/runs/')
        self.assertEqual(resp.status_code, 200)

    def test_anonymous_etl_run_list_forbidden(self):
        resp = self.client.get(f'/api/v1/etl-flows/{self.flow.id}/runs/')
        self.assertEqual(resp.status_code, 403)

    def test_admin_etl_run_graph(self):
        self.client.force_login(self.admin)
        resp = self.client.get(f'/api/v1/etl-runs/{self.etl_run.id}/graph/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_etl_run_graph(self):
        self.client.force_login(self.viewer)
        resp = self.client.get(f'/api/v1/etl-runs/{self.etl_run.id}/graph/')
        self.assertEqual(resp.status_code, 200)

    def test_admin_etl_run_detail(self):
        self.client.force_login(self.admin)
        resp = self.client.get(f'/api/v1/etl-runs/{self.etl_run.id}/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_etl_run_detail(self):
        self.client.force_login(self.viewer)
        resp = self.client.get(f'/api/v1/etl-runs/{self.etl_run.id}/')
        self.assertEqual(resp.status_code, 200)
