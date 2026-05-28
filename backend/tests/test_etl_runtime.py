"""ETL Runtime tests"""
import json
from django.test import Client


class TestETLRuntime:
    def test_run_success(self, admin_user, sample_etl_flow, db):
        c = Client()
        resp = c.post(f'/api/v1/etl-flows/{sample_etl_flow.id}/run/', HTTP_X_ROLE='admin')
        assert resp.status_code == 200
        assert resp.json()['data']['status'] == 'success'

    def test_run_with_force_fail(self, admin_user, db):
        from etl.models import ETLFlow
        flow = ETLFlow.objects.create(name='ForceFail', canvas_json={
            'nodes': [
                {'id': 'n1', 'type': 'source', 'position': {'x': 0, 'y': 0}, 'data': {'label': 'S'}},
                {'id': 'n2', 'type': 'filter', 'position': {'x': 200, 'y': 0}, 'data': {'label': 'F', 'force_fail': True}},
                {'id': 'n3', 'type': 'sink', 'position': {'x': 400, 'y': 0}, 'data': {'label': 'D'}},
            ],
            'edges': [{'id': 'e1', 'source': 'n1', 'target': 'n2'}, {'id': 'e2', 'source': 'n2', 'target': 'n3'}]
        })
        resp = Client().post(f'/api/v1/etl-flows/{flow.id}/run/', HTTP_X_ROLE='admin')
        data = resp.json()['data']
        assert data['status'] == 'failed'
        assert data['success_nodes'] == 1
        assert data['failed_nodes'] == 1
        assert data['skipped_nodes'] == 1

    def test_topological_sort(self):
        from etl.runtime_engine import topological_sort
        nodes = [
            {'id': 'n1', 'type': 'source'},
            {'id': 'n2', 'type': 'filter'},
            {'id': 'n3', 'type': 'sink'},
        ]
        edges = [
            {'source': 'n1', 'target': 'n2'},
            {'source': 'n2', 'target': 'n3'},
        ]
        result = topological_sort(nodes, edges)
        assert len(result) == 3
        assert result[0]['id'] == 'n1'
        assert result[2]['id'] == 'n3'

    def test_topological_sort_cycle(self):
        from etl.runtime_engine import topological_sort
        nodes = [{'id': 'n1'}, {'id': 'n2'}]
        edges = [{'source': 'n1', 'target': 'n2'}, {'source': 'n2', 'target': 'n1'}]
        result = topological_sort(nodes, edges)
        assert len(result) < 2  # cycle detected, not all nodes returned

    def test_empty_nodes(self, admin_user, db):
        from etl.models import ETLFlow
        flow = ETLFlow.objects.create(name='Empty', canvas_json={'nodes': [], 'edges': []})
        resp = Client().post(f'/api/v1/etl-flows/{flow.id}/run/', HTTP_X_ROLE='admin')
        assert resp.status_code == 400
