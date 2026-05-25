"""Workspace CRUD tests"""
import json
from django.test import Client


class TestWorkspace:
    def test_create(self, admin_user, db):
        resp = Client().post('/api/v1/workspaces/', json.dumps({
            'name': 'Test Workspace'
        }), content_type='application/json', HTTP_X_ROLE='admin')
        assert resp.status_code == 201

    def test_add_member(self, admin_user, db):
        from collaboration.models import Workspace
        ws = Workspace.objects.create(name='WS')
        resp = Client().post(f'/api/v1/workspaces/{ws.id}/members/', json.dumps({
            'username': 'zhangsan', 'role': 'member'
        }), content_type='application/json', HTTP_X_ROLE='admin')
        assert resp.status_code == 201

    def test_announcement_crud(self, admin_user, db):
        from collaboration.models import Workspace
        ws = Workspace.objects.create(name='WS')
        c = Client()

        # Create
        resp = c.post(f'/api/v1/workspaces/{ws.id}/announcements/', json.dumps({
            'title': 'Hello', 'content': 'World', 'pinned': True
        }), content_type='application/json', HTTP_X_ROLE='admin')
        assert resp.status_code == 201
        ann_id = resp.json()['data']['id']

        # Update
        resp2 = c.put(f'/api/v1/workspaces/{ws.id}/announcements/{ann_id}/', json.dumps({
            'title': 'Updated'
        }), content_type='application/json', HTTP_X_ROLE='admin')
        assert resp2.status_code == 200

        # Delete
        resp3 = c.delete(f'/api/v1/workspaces/{ws.id}/announcements/{ann_id}/', HTTP_X_ROLE='admin')
        assert resp3.status_code == 200

    def test_cascade_delete(self, admin_user, db):
        from collaboration.models import Workspace
        ws = Workspace.objects.create(name='CascadeTest')
        c = Client()
        c.post(f'/api/v1/workspaces/{ws.id}/announcements/', json.dumps({'title': 'Test'}), content_type='application/json', HTTP_X_ROLE='admin')

        resp = c.delete(f'/api/v1/workspaces/{ws.id}/', HTTP_X_ROLE='admin')
        assert resp.status_code == 200
        # Verify workspace no longer exists
        resp2 = c.get(f'/api/v1/workspaces/{ws.id}/')
        assert resp2.status_code == 404
