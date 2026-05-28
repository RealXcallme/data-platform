"""Audit middleware tests"""
import json
from django.test import Client


class TestAudit:
    def test_auto_log_on_post(self, admin_user, db):
        """POST 操作应自动记录审计"""
        c = Client()
        c.post('/api/v1/datasources/', json.dumps({
            'name': 'AuditTest', 'type': 'MySQL', 'host': '10.0.0.1', 'port': 3306
        }), content_type='application/json', HTTP_X_ROLE='admin')

        from audit.models import AuditLog
        logs = AuditLog.objects.filter(module='datasource', action='post')
        assert logs.exists()

    def test_auto_log_on_delete(self, admin_user, sample_datasource, db):
        Client().delete(f'/api/v1/datasources/{sample_datasource.id}/', HTTP_X_ROLE='admin')

        from audit.models import AuditLog
        assert AuditLog.objects.filter(module='datasource', action='delete').exists()

    def test_audit_list_admin(self, admin_user, db):
        resp = Client().get('/api/v1/audit-logs/', HTTP_X_ROLE='admin')
        assert resp.status_code == 200
        assert 'items' in resp.json()['data']

    def test_audit_filter_by_module(self, admin_user, db):
        c = Client()
        c.post('/api/v1/datasources/', json.dumps({
            'name': 'FilterTest', 'type': 'MySQL', 'host': '10.0.0.1', 'port': 3306
        }), content_type='application/json', HTTP_X_ROLE='admin')

        resp = Client().get('/api/v1/audit-logs/?module=datasource', HTTP_X_ROLE='admin')
        assert all(item['module'] == 'datasource' for item in resp.json()['data']['items'])
