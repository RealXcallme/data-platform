"""RBAC permission tests"""
import json
from django.test import Client


class TestRBAC:
    def test_admin_etl_run(self, admin_user, sample_etl_flow, jwt_token, db):
        access, _ = jwt_token
        resp = Client().post(
            f'/api/v1/etl-flows/{sample_etl_flow.id}/run/',
            HTTP_AUTHORIZATION=f'Bearer {access}'
        )
        assert resp.status_code == 200

    def test_viewer_etl_run_forbidden(self, viewer_user, sample_etl_flow, db):
        c = Client()
        c.login(username='viewer', password='view123')
        resp = c.post(f'/api/v1/etl-flows/{sample_etl_flow.id}/run/', HTTP_X_ROLE='viewer')
        assert resp.status_code == 403

    def test_dev_execute_sync(self, dev_user, db):
        from data.models import DataSource
        from sync.models import SyncTask
        ds = DataSource.objects.create(name='DevDB', type='MySQL', host='10.0.0.1', port=3306)

        c = Client()
        c.login(username='developer', password='dev123')
        create_resp = c.post('/api/v1/sync-tasks/', json.dumps({
            'name': 'Test', 'datasource_id': ds.id, 'mode': 'full', 'target_table': 't',
        }), content_type='application/json', HTTP_X_ROLE='developer')
        task_id = create_resp.json()['data']['id']

        resp = c.post(f'/api/v1/sync-tasks/{task_id}/execute/', HTTP_X_ROLE='developer')
        assert resp.status_code == 200

    def test_viewer_cannot_create_datasource(self, viewer_user, db):
        c = Client()
        resp = c.post('/api/v1/datasources/', json.dumps({
            'name': 'Test', 'type': 'MySQL', 'host': '10.0.0.1', 'port': 3306
        }), content_type='application/json', HTTP_X_ROLE='viewer')
        assert resp.status_code == 403

    def test_audit_view_admin_only(self, admin_user, db):
        resp = Client().get('/api/v1/audit-logs/', HTTP_X_ROLE='admin')
        assert resp.status_code == 200
