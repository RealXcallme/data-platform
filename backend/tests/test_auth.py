"""Auth API tests"""
import json
from django.test import Client


class TestLogin:
    def test_login_success(self, admin_user, db):
        resp = Client().post('/api/v1/auth/login/', json.dumps({'username': 'admin', 'password': 'admin123'}), content_type='application/json')
        data = resp.json()
        assert resp.status_code == 200
        assert 'access_token' in data['data']
        assert 'refresh_token' in data['data']
        assert data['data']['role'] == 'admin'

    def test_login_failure(self, db):
        resp = Client().post('/api/v1/auth/login/', json.dumps({'username': 'admin', 'password': 'wrong'}), content_type='application/json')
        assert resp.status_code == 401

    def test_refresh_token(self, admin_user, db):
        c = Client()
        login_resp = c.post('/api/v1/auth/login/', json.dumps({'username': 'admin', 'password': 'admin123'}), content_type='application/json')
        refresh = login_resp.json()['data']['refresh_token']

        resp = c.post('/api/v1/auth/refresh/', json.dumps({'refresh': refresh}), content_type='application/json')
        assert resp.status_code == 200
        assert 'access_token' in resp.json()['data']

    def test_me_with_token(self, admin_user, jwt_token, db):
        access, _ = jwt_token
        resp = Client().get('/api/v1/auth/me/', HTTP_AUTHORIZATION=f'Bearer {access}')
        assert resp.status_code == 200
        assert resp.json()['data']['user']['username'] == 'admin'

    def test_refresh_blacklist(self, admin_user, db):
        c = Client()
        login_resp = c.post('/api/v1/auth/login/', json.dumps({'username': 'admin', 'password': 'admin123'}), content_type='application/json')
        refresh = login_resp.json()['data']['refresh_token']

        # First refresh should work
        r1 = c.post('/api/v1/auth/refresh/', json.dumps({'refresh': refresh}), content_type='application/json')
        assert r1.status_code == 200

        # Same refresh should fail (blacklisted after rotation)
        r2 = c.post('/api/v1/auth/refresh/', json.dumps({'refresh': refresh}), content_type='application/json')
        assert r2.status_code == 401
