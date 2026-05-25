"""DataSource CRUD tests"""
import json
from django.test import Client


class TestDataSourceCRUD:
    def test_create(self, admin_user, db):
        c = Client()
        resp = c.post('/api/v1/datasources/', json.dumps({
            'name': 'PG-Reports', 'type': 'PostgreSQL', 'host': '10.0.0.50', 'port': 5432
        }), content_type='application/json', HTTP_X_ROLE='admin')
        assert resp.status_code == 201
        assert resp.json()['data']['name'] == 'PG-Reports'

    def test_list(self, admin_user, sample_datasource, db):
        resp = Client().get('/api/v1/datasources/')
        assert resp.status_code == 200
        assert resp.json()['data']['total'] >= 1

    def test_detail(self, admin_user, sample_datasource, db):
        resp = Client().get(f'/api/v1/datasources/{sample_datasource.id}/')
        assert resp.status_code == 200
        assert 'password' not in resp.json()['data']

    def test_update(self, admin_user, sample_datasource, db):
        c = Client()
        resp = c.put(f'/api/v1/datasources/{sample_datasource.id}/', json.dumps({
            'name': 'Updated-MySQL', 'status': 'healthy'
        }), content_type='application/json', HTTP_X_ROLE='admin')
        assert resp.status_code == 200
        assert resp.json()['data']['status'] == 'healthy'

    def test_delete(self, admin_user, sample_datasource, db):
        ds_id = sample_datasource.id
        resp = Client().delete(f'/api/v1/datasources/{ds_id}/', HTTP_X_ROLE='admin')
        assert resp.status_code == 200
        resp2 = Client().get(f'/api/v1/datasources/{ds_id}/')
        assert resp2.status_code == 404

    def test_create_validation(self, admin_user, db):
        resp = Client().post('/api/v1/datasources/', json.dumps({
            'name': '', 'type': 'MySQL', 'host': '10.0.0.1', 'port': 3306
        }), content_type='application/json', HTTP_X_ROLE='admin')
        assert resp.status_code == 400
