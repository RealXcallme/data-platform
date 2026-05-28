"""DataSource CRUD Tests — Django TestCase compatible"""
import json

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from data.models import DataSource


class DataSourceCRUDTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.viewer = User.objects.create_user('viewer', password='viewer123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)

        cls.list_url = reverse('datasource-list')
        cls.sample_payload = {
            'name': 'Test-MySQL',
            'type': 'MySQL',
            'host': '10.0.0.1',
            'port': 3306,
            'database': 'test_db',
            'username': 'root',
            'password': 'secret123',
            'description': '测试数据源',
        }

    def _create_datasource(self):
        return DataSource.objects.create(
            name='DS-' + str(abs(hash(self._testMethodName)) % 10000),
            type='MySQL',
            host='10.0.0.1',
            port=3306,
            database='test',
            username='root',
            password='test123',
            status='unknown',
        )

    # ---------- 创建 ----------

    def test_create_ok(self):
        self.client.force_login(self.admin)
        resp = self.client.post(self.list_url, data=json.dumps(self.sample_payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 201)
        data = resp.json()
        self.assertEqual(data['data']['name'], 'Test-MySQL')
        self.assertNotIn('password', data['data'])

    def test_create_validation_empty_name(self):
        self.client.force_login(self.admin)
        payload = {**self.sample_payload, 'name': ''}
        resp = self.client.post(self.list_url, data=json.dumps(payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 400)

    def test_create_permission_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(self.list_url, data=json.dumps(self.sample_payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    # ---------- 列表 ----------

    def test_list_ok(self):
        self.client.force_login(self.admin)
        self._create_datasource()
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn('items', data['data'])
        self.assertGreaterEqual(data['data']['total'], 1)

    def test_list_search(self):
        self.client.force_login(self.admin)
        self._create_datasource()
        resp = self.client.get(self.list_url, {'search': 'DS-'})
        self.assertEqual(resp.status_code, 200)
        self.assertGreaterEqual(resp.json()['data']['total'], 1)

    def test_list_filter_type(self):
        self.client.force_login(self.admin)
        self._create_datasource()
        resp = self.client.get(self.list_url, {'type': 'MySQL'})
        self.assertEqual(resp.status_code, 200)
        self.assertGreaterEqual(resp.json()['data']['total'], 1)

    def test_list_viewer_can_view(self):
        self.client.force_login(self.viewer)
        self._create_datasource()
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, 200)

    def test_list_unauthenticated(self):
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, 403)

    # ---------- 详情 ----------

    def test_detail_ok(self):
        self.client.force_login(self.admin)
        ds = self._create_datasource()
        url = reverse('datasource-detail', args=[ds.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertEqual(data['name'], ds.name)
        self.assertNotIn('password', data)

    def test_detail_not_found(self):
        self.client.force_login(self.admin)
        url = reverse('datasource-detail', args=[99999])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 404)

    def test_detail_viewer_can_view(self):
        self.client.force_login(self.viewer)
        ds = self._create_datasource()
        url = reverse('datasource-detail', args=[ds.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

    # ---------- 更新 ----------

    def test_update_ok(self):
        self.client.force_login(self.admin)
        ds = self._create_datasource()
        url = reverse('datasource-detail', args=[ds.id])
        payload = {'name': 'Updated-DS'}
        resp = self.client.put(url, data=json.dumps(payload),
                               content_type='application/json')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['data']['name'], 'Updated-DS')

    def test_update_permission_denied(self):
        self.client.force_login(self.viewer)
        ds = self._create_datasource()
        url = reverse('datasource-detail', args=[ds.id])
        resp = self.client.put(url, data=json.dumps({'name': 'X'}),
                               content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    # ---------- 删除 ----------

    def test_delete_ok(self):
        self.client.force_login(self.admin)
        ds = self._create_datasource()
        url = reverse('datasource-detail', args=[ds.id])
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(DataSource.objects.filter(id=ds.id).exists())

    def test_delete_permission_denied(self):
        self.client.force_login(self.viewer)
        ds = self._create_datasource()
        url = reverse('datasource-detail', args=[ds.id])
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, 403)

    # ---------- 测试连接 ----------

    def test_test_connection(self):
        self.client.force_login(self.admin)
        ds = self._create_datasource()
        url = reverse('datasource-test', args=[ds.id])
        resp = self.client.post(url)
        self.assertIn(resp.status_code, [200, 500])
        data = resp.json()
        if resp.status_code == 200:
            self.assertIn('reachable', data['data'])

    # ---------- 健康检查 ----------

    def test_health_check(self):
        self.client.force_login(self.admin)
        self._create_datasource()
        resp = self.client.get(reverse('datasource-health'))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertIn('total', data)
        self.assertIn('healthy', data)
        self.assertIn('abnormal', data)
        self.assertIn('unknown', data)

    # ---------- enabled 字段 ----------

    def test_create_with_enabled(self):
        self.client.force_login(self.admin)
        payload = {**self.sample_payload, 'enabled': False}
        resp = self.client.post(self.list_url, data=json.dumps(payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 201)
        self.assertFalse(resp.json()['data']['enabled'])

    def test_update_enabled(self):
        self.client.force_login(self.admin)
        ds = self._create_datasource()
        url = reverse('datasource-detail', args=[ds.id])
        resp = self.client.put(url, data=json.dumps({'enabled': False}),
                               content_type='application/json')
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(resp.json()['data']['enabled'])

    # ---------- 密码安全 ----------

    def test_password_not_in_response(self):
        self.client.force_login(self.admin)
        ds = self._create_datasource()
        url = reverse('datasource-detail', args=[ds.id])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn('password', resp.json()['data'])

    def test_password_encrypted_at_rest(self):
        self.client.force_login(self.admin)
        resp = self.client.post(self.list_url, data=json.dumps(self.sample_payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 201)
        ds_id = resp.json()['data']['id']
        ds = DataSource.objects.get(id=ds_id)
        self.assertNotEqual(ds.password, 'secret123')
        self.assertEqual(ds.get_password(), 'secret123')

    # ---------- 权限矩阵 ----------

    def test_developer_can_view(self):
        self.client.force_login(self.developer)
        self._create_datasource()
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, 200)

    def test_developer_can_create(self):
        self.client.force_login(self.developer)
        resp = self.client.post(self.list_url, data=json.dumps(self.sample_payload),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 201)

    def test_developer_can_update(self):
        self.client.force_login(self.developer)
        ds = self._create_datasource()
        url = reverse('datasource-detail', args=[ds.id])
        resp = self.client.put(url, data=json.dumps({'name': 'Dev-Updated'}),
                               content_type='application/json')
        self.assertEqual(resp.status_code, 200)

    def test_developer_cannot_delete(self):
        self.client.force_login(self.developer)
        ds = self._create_datasource()
        url = reverse('datasource-detail', args=[ds.id])
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, 403)
