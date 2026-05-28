import json
from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APIRequestFactory, force_authenticate

from .models import Announcement, AnnouncementRead, AnnouncementReceipt, get_user_department_codes
from .views import (
    AnnouncementListCreateView, AnnouncementDetailView,
    AnnouncementStatsView, MyAnnouncementsView,
    AnnouncementReadView, AnnouncementReceiptView,
)


class DepartmentCodeHelperTest(TestCase):
    def setUp(self):
        self.superuser = User.objects.create_superuser('admin', 'admin@test.com', 'pass')
        self.regular = User.objects.create_user('user1', 'user1@test.com', 'pass')

    def test_superuser_returns_none(self):
        self.assertIsNone(get_user_department_codes(self.superuser))

    def test_regular_no_groups_returns_empty(self):
        self.assertEqual(get_user_department_codes(self.regular), [])

    def test_unauthenticated_returns_empty(self):
        self.assertEqual(get_user_department_codes(None), [])


class AnnouncementModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser('admin', 'admin@test.com', 'pass')
        self.announcement = Announcement.objects.create(
            title='Test Announcement',
            content='Test Content',
            created_by=self.user,
            priority='standard',
        )

    def test_create_announcement(self):
        self.assertEqual(self.announcement.title, 'Test Announcement')
        self.assertEqual(self.announcement.status, 'active')

    def test_is_expired_false_when_no_expiry(self):
        self.assertFalse(self.announcement.is_expired)

    def test_is_expired_true_when_past(self):
        self.announcement.expires_at = timezone.now() - timedelta(days=1)
        self.announcement.save()
        self.assertTrue(self.announcement.is_expired)

    def test_is_expired_false_when_future(self):
        self.announcement.expires_at = timezone.now() + timedelta(days=1)
        self.announcement.save()
        self.assertFalse(self.announcement.is_expired)

    def test_is_archived(self):
        self.assertFalse(self.announcement.is_archived)
        self.announcement.status = 'archived'
        self.announcement.save()
        self.assertTrue(self.announcement.is_archived)


class AnnouncementReadModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('user1', 'user1@test.com', 'pass')
        self.announcement = Announcement.objects.create(
            title='Test', content='Content',
            created_by=self.user, priority='standard',
        )

    def test_unique_together(self):
        AnnouncementRead.objects.create(user=self.user, announcement=self.announcement)
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            AnnouncementRead.objects.create(user=self.user, announcement=self.announcement)


class AnnouncementReceiptModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('user1', 'user1@test.com', 'pass')
        self.announcement = Announcement.objects.create(
            title='Test', content='Content',
            created_by=self.user, priority='standard',
        )

    def test_unique_together(self):
        AnnouncementReceipt.objects.create(user=self.user, announcement=self.announcement)
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            AnnouncementReceipt.objects.create(user=self.user, announcement=self.announcement)


class AnnouncementAPITest(TestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.admin = User.objects.create_superuser('admin', 'admin@test.com', 'pass')
        self.user = User.objects.create_user('user1', 'user1@test.com', 'pass')

    def _create_announcement(self, **kwargs):
        defaults = {
            'title': 'Test',
            'content': 'Content',
            'created_by': self.admin,
        }
        defaults.update(kwargs)
        return Announcement.objects.create(**defaults)

    def _json(self, response):
        return json.loads(response.content)

    def test_admin_create_announcement(self):
        data = {
            'title': 'New Announcement',
            'content': 'Hello world',
            'priority': 'high',
            'target_departments': ['engineering', 'sales'],
        }
        request = self.factory.post('/api/v1/announcements/', data, content_type='application/json')
        force_authenticate(request, user=self.admin)
        view = AnnouncementListCreateView.as_view()
        response = view(request)
        self.assertIn(response.status_code, [200, 201])
        body = self._json(response)
        self.assertIn('data', body)
        self.assertEqual(Announcement.objects.count(), 1)
        announcement = Announcement.objects.first()
        self.assertEqual(announcement.created_by, self.admin)
        self.assertEqual(announcement.target_departments, ['engineering', 'sales'])

    def test_user_cannot_create_announcement(self):
        data = {'title': 'Hack', 'content': 'Bad'}
        request = self.factory.post('/api/v1/announcements/', data, content_type='application/json')
        force_authenticate(request, user=self.user)
        view = AnnouncementListCreateView.as_view()
        response = view(request)
        self.assertEqual(response.status_code, 403)

    def test_admin_list_all_announcements(self):
        self._create_announcement(title='A')
        self._create_announcement(title='B', status='archived', archived_at=timezone.now())
        request = self.factory.get('/api/v1/announcements/')
        force_authenticate(request, user=self.admin)
        view = AnnouncementListCreateView.as_view()
        response = view(request)
        body = self._json(response)
        items = body['data']['items']
        self.assertGreaterEqual(len(items), 2)

    def test_admin_filter_by_status(self):
        self._create_announcement(title='Active')
        self._create_announcement(title='Archived', status='archived', archived_at=timezone.now())
        request = self.factory.get('/api/v1/announcements/?status=archived')
        force_authenticate(request, user=self.admin)
        view = AnnouncementListCreateView.as_view()
        response = view(request)
        body = self._json(response)
        items = body['data']['items']
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['title'], 'Archived')

    def test_admin_update_announcement(self):
        ann = self._create_announcement(title='Old Title')
        data = {'title': 'New Title'}
        request = self.factory.put(f'/api/v1/announcements/{ann.id}/', data, content_type='application/json')
        force_authenticate(request, user=self.admin)
        view = AnnouncementDetailView.as_view()
        response = view(request, pk=ann.id)
        self.assertEqual(response.status_code, 200)
        ann.refresh_from_db()
        self.assertEqual(ann.title, 'New Title')

    def test_user_cannot_update_announcement(self):
        ann = self._create_announcement(title='Title')
        data = {'title': 'Hacked'}
        request = self.factory.put(f'/api/v1/announcements/{ann.id}/', data, content_type='application/json')
        force_authenticate(request, user=self.user)
        view = AnnouncementDetailView.as_view()
        response = view(request, pk=ann.id)
        self.assertEqual(response.status_code, 403)

    def test_admin_archive_announcement(self):
        ann = self._create_announcement(title='To Archive')
        request = self.factory.delete(f'/api/v1/announcements/{ann.id}/')
        force_authenticate(request, user=self.admin)
        view = AnnouncementDetailView.as_view()
        response = view(request, pk=ann.id)
        self.assertEqual(response.status_code, 200)
        ann.refresh_from_db()
        self.assertEqual(ann.status, 'archived')
        self.assertIsNotNone(ann.archived_at)

    def test_admin_view_stats(self):
        ann = self._create_announcement(title='Stats Test')
        AnnouncementRead.objects.create(user=self.user, announcement=ann)
        request = self.factory.get(f'/api/v1/announcements/{ann.id}/stats/')
        force_authenticate(request, user=self.admin)
        view = AnnouncementStatsView.as_view()
        response = view(request, pk=ann.id)
        self.assertEqual(response.status_code, 200)

    def test_user_my_announcements_public(self):
        self._create_announcement(title='Public', target_departments=None)
        request = self.factory.get('/api/v1/announcements/my/')
        force_authenticate(request, user=self.user)
        view = MyAnnouncementsView.as_view()
        response = view(request)
        body = self._json(response)
        items = body['data']['items']
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['title'], 'Public')

    def test_user_my_announcements_department_filtered(self):
        self._create_announcement(title='Public', target_departments=None)
        self._create_announcement(title='Engineering Only', target_departments=['engineering'])
        request = self.factory.get('/api/v1/announcements/my/')
        force_authenticate(request, user=self.user)
        view = MyAnnouncementsView.as_view()
        response = view(request)
        body = self._json(response)
        items = body['data']['items']
        titles = [i['title'] for i in items]
        self.assertIn('Public', titles)
        self.assertNotIn('Engineering Only', titles)

    def test_user_my_announcements_expired_excluded(self):
        self._create_announcement(title='Expired', expires_at=timezone.now() - timedelta(days=1))
        request = self.factory.get('/api/v1/announcements/my/')
        force_authenticate(request, user=self.user)
        view = MyAnnouncementsView.as_view()
        response = view(request)
        body = self._json(response)
        items = body['data']['items']
        titles = [i['title'] for i in items]
        self.assertNotIn('Expired', titles)

    def test_user_my_announcements_archived_excluded(self):
        self._create_announcement(title='Archived', status='archived', archived_at=timezone.now())
        request = self.factory.get('/api/v1/announcements/my/')
        force_authenticate(request, user=self.user)
        view = MyAnnouncementsView.as_view()
        response = view(request)
        body = self._json(response)
        items = body['data']['items']
        titles = [i['title'] for i in items]
        self.assertNotIn('Archived', titles)

    def test_user_mark_read(self):
        ann = self._create_announcement(title='Read Me')
        request = self.factory.post(f'/api/v1/announcements/{ann.id}/read/')
        force_authenticate(request, user=self.user)
        view = AnnouncementReadView.as_view()
        response = view(request, pk=ann.id)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(AnnouncementRead.objects.filter(user=self.user, announcement=ann).exists())

    def test_user_mark_read_idempotent(self):
        ann = self._create_announcement(title='Read Me')
        request = self.factory.post(f'/api/v1/announcements/{ann.id}/read/')
        force_authenticate(request, user=self.user)
        view = AnnouncementReadView.as_view()
        view(request, pk=ann.id)
        view(request, pk=ann.id)
        self.assertEqual(AnnouncementRead.objects.filter(user=self.user, announcement=ann).count(), 1)

    def test_user_cannot_read_archived_announcement(self):
        ann = self._create_announcement(title='Archived', status='archived', archived_at=timezone.now())
        request = self.factory.post(f'/api/v1/announcements/{ann.id}/read/')
        force_authenticate(request, user=self.user)
        view = AnnouncementReadView.as_view()
        response = view(request, pk=ann.id)
        self.assertEqual(response.status_code, 403)

    def test_user_confirm_receipt(self):
        ann = self._create_announcement(title='Receipt Me')
        data = {'notes': 'Got it!'}
        request = self.factory.post(f'/api/v1/announcements/{ann.id}/receipt/', data, content_type='application/json')
        force_authenticate(request, user=self.user)
        view = AnnouncementReceiptView.as_view()
        response = view(request, pk=ann.id)
        self.assertEqual(response.status_code, 200)
        receipt = AnnouncementReceipt.objects.get(user=self.user, announcement=ann)
        self.assertEqual(receipt.notes, 'Got it!')

    def test_user_receipt_idempotent(self):
        ann = self._create_announcement(title='Receipt Me')
        request = self.factory.post(f'/api/v1/announcements/{ann.id}/receipt/')
        force_authenticate(request, user=self.user)
        view = AnnouncementReceiptView.as_view()
        view(request, pk=ann.id)
        view(request, pk=ann.id)
        self.assertEqual(AnnouncementReceipt.objects.filter(user=self.user, announcement=ann).count(), 1)

    def test_unauthenticated_access_denied(self):
        request = self.factory.get('/api/v1/announcements/my/')
        view = MyAnnouncementsView.as_view()
        response = view(request)
        self.assertEqual(response.status_code, 401)

    def test_my_announcements_with_is_read_flag(self):
        ann = self._create_announcement(title='Flag Test')
        AnnouncementRead.objects.create(user=self.user, announcement=ann)
        request = self.factory.get('/api/v1/announcements/my/')
        force_authenticate(request, user=self.user)
        view = MyAnnouncementsView.as_view()
        response = view(request)
        body = self._json(response)
        items = body['data']['items']
        self.assertTrue(items[0]['is_read'])

    def test_my_announcements_with_has_receipt_flag(self):
        ann = self._create_announcement(title='Receipt Flag')
        AnnouncementReceipt.objects.create(user=self.user, announcement=ann)
        request = self.factory.get('/api/v1/announcements/my/')
        force_authenticate(request, user=self.user)
        view = MyAnnouncementsView.as_view()
        response = view(request)
        body = self._json(response)
        items = body['data']['items']
        self.assertTrue(items[0]['has_receipt'])
