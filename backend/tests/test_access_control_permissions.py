"""Access Control Permission Tests — Django TestCase"""
import json

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from access_control.models import DepartmentIsolationPolicy, ResourceAccessRule


class AccessControlPermissionTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.policy = DepartmentIsolationPolicy.objects.create(
            department='Security', project='DataPlatform',
            data_domain='all', owner='admin',
        )
        cls.rule = ResourceAccessRule.objects.create(
            resource_name='test_table', subject_name='viewer',
            resource_type='table', subject_type='user',
        )

        cls.policy_list_url = reverse('access_control_policies:access-policy-list')
        cls.policy_detail_url = reverse('access_control_policies:access-policy-detail', args=[cls.policy.id])
        cls.rule_list_url = reverse('access_control_rules:access-rule-list')
        cls.rule_detail_url = reverse('access_control_rules:access-rule-detail', args=[cls.rule.id])

    def _policy_payload(self):
        return {
            'department': 'DeptX', 'project': 'ProjX',
            'data_domain': 'domainX', 'owner': 'admin',
            'isolation_level': 'normal', 'status': 'enabled',
        }

    def _rule_payload(self):
        return {
            'resource_name': 'new_table', 'subject_name': 'developer',
            'resource_type': 'table', 'subject_type': 'user',
            'status': 'active',
        }

    # ==================== Admin: full access ====================

    def test_admin_policy_list(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.policy_list_url)
        self.assertEqual(resp.status_code, 200)

    def test_admin_policy_create(self):
        self.client.force_login(self.admin)
        resp = self.client.post(self.policy_list_url, data=json.dumps(self._policy_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_admin_policy_detail(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.policy_detail_url)
        self.assertEqual(resp.status_code, 200)

    def test_admin_policy_update(self):
        self.client.force_login(self.admin)
        resp = self.client.put(self.policy_detail_url, data=json.dumps(self._policy_payload()),
                               content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_admin_policy_delete(self):
        self.client.force_login(self.admin)
        p = DepartmentIsolationPolicy.objects.create(
            department='Temp', project='Tmp', data_domain='tmp', owner='admin',
        )
        url = reverse('access_control_policies:access-policy-detail', args=[p.id])
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, 200)

    def test_admin_rule_list(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.rule_list_url)
        self.assertEqual(resp.status_code, 200)

    def test_admin_rule_create(self):
        self.client.force_login(self.admin)
        resp = self.client.post(self.rule_list_url, data=json.dumps(self._rule_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_admin_rule_detail(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.rule_detail_url)
        self.assertEqual(resp.status_code, 200)

    def test_admin_rule_update(self):
        self.client.force_login(self.admin)
        resp = self.client.put(self.rule_detail_url, data=json.dumps(self._rule_payload()),
                               content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_admin_rule_delete(self):
        self.client.force_login(self.admin)
        r = ResourceAccessRule.objects.create(
            resource_name='tmp', subject_name='tmp',
            resource_type='table', subject_type='user',
        )
        url = reverse('access_control_rules:access-rule-detail', args=[r.id])
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, 200)

    # ==================== Developer: view/create/update OK, delete 403 ====================

    def test_developer_policy_list(self):
        self.client.force_login(self.developer)
        resp = self.client.get(self.policy_list_url)
        self.assertEqual(resp.status_code, 200)

    def test_developer_policy_create(self):
        self.client.force_login(self.developer)
        resp = self.client.post(self.policy_list_url, data=json.dumps(self._policy_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_developer_policy_update(self):
        self.client.force_login(self.developer)
        resp = self.client.put(self.policy_detail_url, data=json.dumps(self._policy_payload()),
                               content_type='application/json')
        self.assertIn(resp.status_code, (200, 201))

    def test_developer_policy_delete_forbidden(self):
        self.client.force_login(self.developer)
        resp = self.client.delete(self.policy_detail_url)
        self.assertEqual(resp.status_code, 403)

    def test_developer_rule_delete_forbidden(self):
        self.client.force_login(self.developer)
        resp = self.client.delete(self.rule_detail_url)
        self.assertEqual(resp.status_code, 403)

    # ==================== Viewer: only view, no write ====================

    def test_viewer_policy_list(self):
        self.client.force_login(self.viewer)
        resp = self.client.get(self.policy_list_url)
        self.assertEqual(resp.status_code, 200)

    def test_viewer_policy_create_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(self.policy_list_url, data=json.dumps(self._policy_payload()),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_policy_update_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.put(self.policy_detail_url, data=json.dumps(self._policy_payload()),
                               content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_policy_delete_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.delete(self.policy_detail_url)
        self.assertEqual(resp.status_code, 403)

    def test_viewer_rule_create_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.post(self.rule_list_url, data=json.dumps(self._rule_payload()),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_rule_update_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.put(self.rule_detail_url, data=json.dumps(self._rule_payload()),
                               content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_viewer_rule_delete_forbidden(self):
        self.client.force_login(self.viewer)
        resp = self.client.delete(self.rule_detail_url)
        self.assertEqual(resp.status_code, 403)

    # ==================== Anonymous: rejected (401 from IsAuthenticated) ====================

    def test_anonymous_policy_list_forbidden(self):
        resp = self.client.get(self.policy_list_url)
        self.assertEqual(resp.status_code, 401)

    def test_anonymous_rule_list_forbidden(self):
        resp = self.client.get(self.rule_list_url)
        self.assertEqual(resp.status_code, 401)

    def test_anonymous_policy_create_forbidden(self):
        resp = self.client.post(self.policy_list_url, data=json.dumps(self._policy_payload()),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 401)

    def test_anonymous_rule_create_forbidden(self):
        resp = self.client.post(self.rule_list_url, data=json.dumps(self._rule_payload()),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 401)
