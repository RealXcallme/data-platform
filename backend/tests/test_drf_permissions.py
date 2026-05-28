"""Test RBACPermission (DRF) + PermissionMixin (Django View) framework."""
import json

from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from django.views import View
from django.urls import path, reverse

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.test import APIRequestFactory

from permissions.drf_permissions import RBACPermission
from common.mixins import PermissionMixin
from data.models import DataSource
from sync.models import SyncTask
from access_control.models import DepartmentIsolationPolicy, ResourceAccessRule


# ==================== Stub DRF Views for unit tests ====================

class StubDRFSingleView(APIView):
    permission_classes = [IsAuthenticated, RBACPermission]
    permission_required = 'sync:view'

    def get(self, request):
        return Response({'ok': True})


class StubDRFMapView(APIView):
    permission_classes = [IsAuthenticated, RBACPermission]
    permission_map = {'GET': 'sync:view', 'POST': 'sync:create'}

    def get(self, request):
        return Response({'ok': True})

    def post(self, request):
        return Response({'ok': True})


class StubDRFListView(APIView):
    permission_classes = [IsAuthenticated, RBACPermission]
    permission_required = ['sync:view', 'etl:view']

    def get(self, request):
        return Response({'ok': True})


class StubDRFNoPermView(APIView):
    permission_classes = [IsAuthenticated, RBACPermission]

    def get(self, request):
        return Response({'ok': True})


# ==================== Stub Plain Views for unit tests ====================

class StubPlainSingleView(PermissionMixin, View):
    permission_required = 'sync:view'

    def get(self, request):
        from django.http import JsonResponse
        return JsonResponse({'ok': True})


class StubPlainMapView(PermissionMixin, View):
    permission_map = {'GET': 'sync:view', 'POST': 'sync:create'}

    def get(self, request):
        from django.http import JsonResponse
        return JsonResponse({'ok': True})

    def post(self, request):
        from django.http import JsonResponse
        return JsonResponse({'ok': True})


class StubPlainListView(PermissionMixin, View):
    permission_required = ['sync:view', 'etl:view']

    def get(self, request):
        from django.http import JsonResponse
        return JsonResponse({'ok': True})


class StubPlainNoPermView(PermissionMixin, View):
    def get(self, request):
        from django.http import JsonResponse
        return JsonResponse({'ok': True})


# ==================== DRF RBACPermission Unit Tests ====================

@override_settings(ROOT_URLCONF=__name__)
class RBACPermissionUnitTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.ds = DataSource.objects.create(
            name='TestDS', type='MySQL', host='10.0.0.1', port=3306,
            database='test', username='root', password='x',
        )

        cls.factory = APIRequestFactory()

    def _auth_drf(self, request, user):
        request.user = user
        request.auth = None
        return request

    # --- permission_required (single string) ---

    def test_single_admin_bypass(self):
        view = StubDRFSingleView.as_view()
        request = self._auth_drf(self.factory.get('/'), self.admin)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)

    def test_single_developer_allowed(self):
        view = StubDRFSingleView.as_view()
        request = self._auth_drf(self.factory.get('/'), self.developer)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)

    def test_single_viewer_allowed(self):
        view = StubDRFSingleView.as_view()
        request = self._auth_drf(self.factory.get('/'), self.viewer)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)

    def test_single_anonymous_rejected(self):
        view = StubDRFSingleView.as_view()
        request = self.factory.get('/')
        resp = view(request)
        self.assertIn(resp.status_code, (401, 403))

    # --- permission_map ---

    def test_map_admin_bypass_get(self):
        view = StubDRFMapView.as_view()
        request = self._auth_drf(self.factory.get('/'), self.admin)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)

    def test_map_developer_get_allowed(self):
        view = StubDRFMapView.as_view()
        request = self._auth_drf(self.factory.get('/'), self.developer)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)

    def test_map_developer_post_allowed(self):
        view = StubDRFMapView.as_view()
        request = self._auth_drf(self.factory.post('/', {}), self.developer)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)

    def test_map_viewer_post_denied(self):
        view = StubDRFMapView.as_view()
        request = self._auth_drf(self.factory.post('/', {}), self.viewer)
        resp = view(request)
        self.assertEqual(resp.status_code, 403)

    def test_map_viewer_get_allowed(self):
        view = StubDRFMapView.as_view()
        request = self._auth_drf(self.factory.get('/'), self.viewer)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)

    def test_map_anonymous_rejected(self):
        view = StubDRFMapView.as_view()
        request = self.factory.get('/')
        resp = view(request)
        self.assertIn(resp.status_code, (401, 403))

    # --- multi-permission array ---

    def test_list_developer_allowed(self):
        view = StubDRFListView.as_view()
        request = self._auth_drf(self.factory.get('/'), self.developer)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)

    def test_list_viewer_allowed(self):
        view = StubDRFListView.as_view()
        request = self._auth_drf(self.factory.get('/'), self.viewer)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)

    def test_list_developer_denied_no_match(self):
        class StubNoMatch(APIView):
            permission_classes = [IsAuthenticated, RBACPermission]
            permission_required = ['nonexistent:perm', 'other:perm']

            def get(self, request):
                return Response({'ok': True})

        view = StubNoMatch.as_view()
        request = self._auth_drf(self.factory.get('/'), self.developer)
        resp = view(request)
        self.assertEqual(resp.status_code, 403)

    # --- no permission_required = allowed ---

    def test_no_perm_developer_allowed(self):
        view = StubDRFNoPermView.as_view()
        request = self._auth_drf(self.factory.get('/'), self.developer)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)

    def test_no_perm_viewer_allowed(self):
        view = StubDRFNoPermView.as_view()
        request = self._auth_drf(self.factory.get('/'), self.viewer)
        resp = view(request)
        self.assertEqual(resp.status_code, 200)


# ==================== PermissionMixin Unit Tests ====================

@override_settings(ROOT_URLCONF=__name__)
class PermissionMixinUnitTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.ds = DataSource.objects.create(
            name='TestDS', type='MySQL', host='10.0.0.1', port=3306,
            database='test', username='root', password='x',
        )

    def _get_request(self, method='get', user=None):
        from django.test import RequestFactory
        factory = RequestFactory()
        request = getattr(factory, method)('/')
        if user is not None:
            request.user = user
        return request

    # --- permission_required ---

    def test_single_admin_bypass(self):
        resp = StubPlainSingleView.as_view()(self._get_request(user=self.admin))
        self.assertEqual(resp.status_code, 200)

    def test_single_developer_allowed(self):
        resp = StubPlainSingleView.as_view()(self._get_request(user=self.developer))
        self.assertEqual(resp.status_code, 200)

    def test_single_viewer_allowed(self):
        resp = StubPlainSingleView.as_view()(self._get_request(user=self.viewer))
        self.assertEqual(resp.status_code, 200)

    def test_single_anonymous_rejected(self):
        resp = StubPlainSingleView.as_view()(self._get_request())
        self.assertEqual(resp.status_code, 403)

    # --- permission_map ---

    def test_map_admin_bypass(self):
        resp = StubPlainMapView.as_view()(self._get_request(user=self.admin))
        self.assertEqual(resp.status_code, 200)

    def test_map_developer_get_allowed(self):
        resp = StubPlainMapView.as_view()(self._get_request(user=self.developer))
        self.assertEqual(resp.status_code, 200)

    def test_map_viewer_post_denied(self):
        resp = StubPlainMapView.as_view()(self._get_request(method='post', user=self.viewer))
        self.assertEqual(resp.status_code, 403)

    def test_map_anonymous_rejected(self):
        resp = StubPlainMapView.as_view()(self._get_request())
        self.assertEqual(resp.status_code, 403)

    # --- multi-permission array ---

    def test_list_developer_allowed(self):
        resp = StubPlainListView.as_view()(self._get_request(user=self.developer))
        self.assertEqual(resp.status_code, 200)

    def test_list_viewer_allowed(self):
        resp = StubPlainListView.as_view()(self._get_request(user=self.viewer))
        self.assertEqual(resp.status_code, 200)

    def test_list_developer_denied_no_match(self):
        class StubNoMatch(PermissionMixin, View):
            permission_required = ['nonexistent:perm']

            def get(self, request):
                from django.http import JsonResponse
                return JsonResponse({'ok': True})

        resp = StubNoMatch.as_view()(self._get_request(user=self.developer))
        self.assertEqual(resp.status_code, 403)

    # --- no permission = allowed ---

    def test_no_perm_developer_allowed(self):
        resp = StubPlainNoPermView.as_view()(self._get_request(user=self.developer))
        self.assertEqual(resp.status_code, 200)

    def test_no_perm_viewer_allowed(self):
        resp = StubPlainNoPermView.as_view()(self._get_request(user=self.viewer))
        self.assertEqual(resp.status_code, 200)


# ==================== Integration Tests — DRF Views ====================

class RBACPermissionIntegrationTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.policy = DepartmentIsolationPolicy.objects.create(
            department='TestDept', project='TestProj',
            data_domain='all', owner='admin', status='enabled',
        )
        cls.rule = ResourceAccessRule.objects.create(
            resource_name='test_table', subject_name='viewer',
            resource_type='table', subject_type='user', status='active',
        )

        cls.policy_list_url = reverse('access_control_policies:access-policy-list')
        cls.policy_detail_url = reverse('access_control_policies:access-policy-detail', args=[cls.policy.id])
        cls.rule_list_url = reverse('access_control_rules:access-rule-list')
        cls.rule_detail_url = reverse('access_control_rules:access-rule-detail', args=[cls.rule.id])

    def _policy_payload(self):
        return {
            'department': 'IntDept', 'project': 'IntProj',
            'data_domain': 'domainX', 'owner': 'admin',
            'isolation_level': 'normal', 'status': 'enabled',
        }

    # --- permission_map: policies ---

    def test_perm_map_policy_admin_get(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.policy_list_url)
        self.assertEqual(resp.status_code, 200)

    def test_perm_map_policy_admin_post(self):
        self.client.force_login(self.admin)
        resp = self.client.post(self.policy_list_url, data=json.dumps(self._policy_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_perm_map_policy_developer_get(self):
        self.client.force_login(self.developer)
        resp = self.client.get(self.policy_list_url)
        self.assertEqual(resp.status_code, 200)

    def test_perm_map_policy_developer_post(self):
        self.client.force_login(self.developer)
        resp = self.client.post(self.policy_list_url, data=json.dumps(self._policy_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_perm_map_policy_viewer_get(self):
        self.client.force_login(self.viewer)
        resp = self.client.get(self.policy_list_url)
        self.assertEqual(resp.status_code, 200)

    def test_perm_map_policy_viewer_post_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(self.policy_list_url, data=json.dumps(self._policy_payload()),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_perm_map_policy_anonymous_get(self):
        resp = self.client.get(self.policy_list_url)
        self.assertEqual(resp.status_code, 401)

    # --- permission_map: policy detail ---

    def test_perm_map_policy_detail_admin_delete(self):
        self.client.force_login(self.admin)
        p = DepartmentIsolationPolicy.objects.create(
            department='Tmp', project='Tmp', data_domain='tmp', owner='admin',
        )
        url = reverse('access_control_policies:access-policy-detail', args=[p.id])
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, 200)

    def test_perm_map_policy_detail_developer_delete_denied(self):
        self.client.force_login(self.developer)
        resp = self.client.delete(self.policy_detail_url)
        self.assertEqual(resp.status_code, 403)

    def test_perm_map_policy_detail_viewer_delete_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.delete(self.policy_detail_url)
        self.assertEqual(resp.status_code, 403)

    def test_perm_map_policy_detail_viewer_put_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.put(self.policy_detail_url, data=json.dumps(self._policy_payload()),
                               content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_perm_map_policy_detail_developer_put_allowed(self):
        self.client.force_login(self.developer)
        resp = self.client.put(self.policy_detail_url, data=json.dumps(self._policy_payload()),
                               content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    # --- permission_map: rules ---

    def test_perm_map_rule_admin_get(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.rule_list_url)
        self.assertEqual(resp.status_code, 200)

    def test_perm_map_rule_viewer_get_allowed(self):
        self.client.force_login(self.viewer)
        resp = self.client.get(self.rule_list_url)
        self.assertEqual(resp.status_code, 200)

    def test_perm_map_rule_viewer_post_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(self.rule_list_url, data=json.dumps({
            'resource_name': 'new', 'subject_name': 'dev',
            'resource_type': 'table', 'subject_type': 'user', 'status': 'active',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_perm_map_rule_detail_viewer_put_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.put(self.rule_detail_url, data=json.dumps({
            'resource_name': 'new', 'subject_name': 'dev',
            'resource_type': 'table', 'subject_type': 'user', 'status': 'active',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_perm_map_rule_detail_viewer_delete_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.delete(self.rule_detail_url)
        self.assertEqual(resp.status_code, 403)


# ==================== Integration Tests — PermissionMixin Views ====================

class PermissionMixinIntegrationTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.ds = DataSource.objects.create(
            name='TestDS', type='MySQL', host='10.0.0.1', port=3306,
            database='test', username='root', password='x',
        )

        cls.task = SyncTask.objects.create(
            name='TestTask', datasource=cls.ds,
            mode='full', target_table='t',
            frequency='manual', status='paused',
        )

    # --- sync:list permission_map ---

    def test_sync_list_admin_get(self):
        self.client.force_login(self.admin)
        resp = self.client.get('/api/v1/sync-tasks/')
        self.assertEqual(resp.status_code, 200)

    def test_sync_list_developer_get(self):
        self.client.force_login(self.developer)
        resp = self.client.get('/api/v1/sync-tasks/')
        self.assertEqual(resp.status_code, 200)

    def test_sync_list_developer_post(self):
        self.client.force_login(self.developer)
        resp = self.client.post('/api/v1/sync-tasks/', data=json.dumps({
            'name': 'DevTask', 'datasource_id': self.ds.id,
            'mode': 'full', 'target_table': 't2',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 201)

    def test_sync_list_viewer_post_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.post('/api/v1/sync-tasks/', data=json.dumps({
            'name': 'ViewerTask', 'datasource_id': self.ds.id,
            'mode': 'full', 'target_table': 't3',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_sync_list_viewer_get_allowed(self):
        self.client.force_login(self.viewer)
        resp = self.client.get('/api/v1/sync-tasks/')
        self.assertEqual(resp.status_code, 200)

    def test_sync_list_anonymous_rejected(self):
        resp = self.client.get('/api/v1/sync-tasks/')
        self.assertEqual(resp.status_code, 403)

    # --- sync:detail permission_map ---

    def test_sync_detail_viewer_delete_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.delete(f'/api/v1/sync-tasks/{self.task.id}/')
        self.assertEqual(resp.status_code, 403)

    def test_sync_detail_viewer_put_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.put(f'/api/v1/sync-tasks/{self.task.id}/', data=json.dumps({
            'name': 'Renamed',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_sync_detail_developer_delete_denied(self):
        self.client.force_login(self.developer)
        resp = self.client.delete(f'/api/v1/sync-tasks/{self.task.id}/')
        self.assertEqual(resp.status_code, 403)

    def test_sync_detail_admin_delete_allowed(self):
        self.client.force_login(self.admin)
        t = SyncTask.objects.create(
            name='AdminDel', datasource=self.ds,
            mode='full', target_table='td', frequency='manual',
        )
        resp = self.client.delete(f'/api/v1/sync-tasks/{t.id}/')
        self.assertEqual(resp.status_code, 200)

    # --- sync:enable permission_required ---

    def test_sync_enable_developer_allowed(self):
        self.client.force_login(self.developer)
        resp = self.client.post(f'/api/v1/sync-tasks/{self.task.id}/enable/')
        self.assertEqual(resp.status_code, 200)

    def test_sync_enable_viewer_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(f'/api/v1/sync-tasks/{self.task.id}/enable/')
        self.assertEqual(resp.status_code, 403)

    # --- sync:execute permission_required ---

    def test_sync_execute_developer_allowed(self):
        from unittest.mock import patch
        self.client.force_login(self.developer)
        with patch('sync.views.async_sync_execute.delay'):
            resp = self.client.post(f'/api/v1/sync-tasks/{self.task.id}/execute/')
        self.assertEqual(resp.status_code, 200)

    def test_sync_execute_viewer_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(f'/api/v1/sync-tasks/{self.task.id}/execute/')
        self.assertEqual(resp.status_code, 403)

    # --- datasource permission_map ---

    def test_datasource_list_viewer_get(self):
        self.client.force_login(self.viewer)
        resp = self.client.get('/api/v1/datasources/')
        self.assertEqual(resp.status_code, 200)

    def test_datasource_list_viewer_post_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.post('/api/v1/datasources/', data=json.dumps({
            'name': 'VDS', 'type': 'MySQL', 'host': '10.0.0.1', 'port': 3306,
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_datasource_detail_viewer_delete_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.delete(f'/api/v1/datasources/{self.ds.id}/')
        self.assertEqual(resp.status_code, 403)

    def test_datasource_test_anonymous_rejected(self):
        resp = self.client.post(f'/api/v1/datasources/{self.ds.id}/test/')
        self.assertEqual(resp.status_code, 403)

    # --- etl permission_map ---

    def test_etl_list_viewer_get(self):
        self.client.force_login(self.viewer)
        resp = self.client.get('/api/v1/etl-flows/')
        self.assertEqual(resp.status_code, 200)

    def test_etl_list_viewer_post_denied(self):
        self.client.force_login(self.viewer)
        resp = self.client.post('/api/v1/etl-flows/', data=json.dumps({
            'name': 'VFlow',
        }), content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    # --- execution permission_required ---

    def test_execution_list_viewer_get(self):
        self.client.force_login(self.viewer)
        resp = self.client.get('/api/v1/executions/')
        self.assertEqual(resp.status_code, 200)

    def test_execution_list_anonymous_rejected(self):
        resp = self.client.get('/api/v1/executions/')
        self.assertEqual(resp.status_code, 403)
