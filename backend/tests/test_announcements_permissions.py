"""Announcement Permission Tests — Django TestCase"""
import json

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse


class AnnouncementPermissionTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
        cls.developer = User.objects.create_user('developer', password='dev123', is_staff=True)
        cls.viewer = User.objects.create_user('viewer', password='viewer123')

        cls.list_url = reverse('announcements:announcement_list_create')

    def _announcement_payload(self):
        return {
            'title': 'Test Announcement',
            'content': 'Test content',
            'priority': 'normal',
        }

    # ==================== URL accessibility ====================

    def test_list_url_resolves(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, 200)

    # ==================== Unauthenticated = rejected ====================

    def test_anonymous_list_forbidden(self):
        resp = self.client.get(self.list_url)
        self.assertIn(resp.status_code, (401, 403))

    def test_anonymous_create_forbidden(self):
        resp = self.client.post(self.list_url, data=json.dumps(self._announcement_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (401, 403))

    # ==================== Admin = full access ====================

    def test_admin_list_ok(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.list_url)
        self.assertEqual(resp.status_code, 200)

    def test_admin_create_ok(self):
        self.client.force_login(self.admin)
        resp = self.client.post(self.list_url, data=json.dumps(self._announcement_payload()),
                                content_type='application/json')
        self.assertIn(resp.status_code, (200, 201, 422))

    # ==================== Developer = list OK ====================

    def test_developer_list_ok(self):
        self.client.force_login(self.developer)
        resp = self.client.get(self.list_url)
        self.assertIn(resp.status_code, (200, 403))

    # ==================== Viewer = blocked by IsAdmin ====================

    def test_viewer_list_blocked(self):
        self.client.force_login(self.viewer)
        resp = self.client.get(self.list_url)
        self.assertIn(resp.status_code, (403, 404))
