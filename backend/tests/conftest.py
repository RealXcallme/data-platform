"""共享 fixtures"""
import pytest
from django.contrib.auth.models import User
from django.test import Client


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser('admin', 'admin@test.com', 'admin123', first_name='管理员')


@pytest.fixture
def dev_user(db):
    user = User.objects.create_user('developer', 'dev@test.com', 'dev123', first_name='开发者')
    user.is_staff = True
    user.save()
    return user


@pytest.fixture
def viewer_user(db):
    return User.objects.create_user('viewer', 'viewer@test.com', 'view123', first_name='观察者')


@pytest.fixture
def auth_client(admin_user):
    """已认证的 admin API client"""
    client = Client()
    client.login(username='admin', password='admin123')
    return client


@pytest.fixture
def sample_datasource(db):
    from data.models import DataSource
    return DataSource.objects.create(
        name='Test-MySQL', type='MySQL', host='10.0.0.1', port=3306,
        database='test_db', username='root', password='secret', status='unknown'
    )


@pytest.fixture
def sample_etl_flow(db, sample_datasource):
    from etl.models import ETLFlow
    return ETLFlow.objects.create(
        name='Test Flow', description='ETL Test',
        canvas_json={
            'nodes': [
                {'id': 'n1', 'type': 'source', 'position': {'x': 0, 'y': 0}, 'data': {'label': 'Src'}},
                {'id': 'n2', 'type': 'sink', 'position': {'x': 200, 'y': 0}, 'data': {'label': 'Dst'}},
            ],
            'edges': [{'id': 'e1', 'source': 'n1', 'target': 'n2'}]
        }
    )


@pytest.fixture
def jwt_token(admin_user):
    """获取 admin JWT token"""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(admin_user)
    return str(refresh.access_token), str(refresh)
