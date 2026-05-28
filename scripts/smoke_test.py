"""Smoke test for the data platform API.

Usage:
    python scripts/smoke_test.py [BASE_URL]      # default http://127.0.0.1:8000
    python scripts/smoke_test.py http://localhost   # via nginx (port 80)

Exits with non-zero status if any check fails.
"""
import json
import sys
from urllib import request, error, parse

BASE = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else 'http://127.0.0.1:8000'
ADMIN_USER = 'admin'
ADMIN_PASS = 'admin123'


def _req(method, path, token=None, body=None, expect=200):
    url = BASE + path
    data = None
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    if body is not None:
        data = json.dumps(body).encode('utf-8')
    req = request.Request(url, data=data, headers=headers, method=method)
    try:
        resp = request.urlopen(req, timeout=10)
        return resp.getcode(), json.loads(resp.read().decode('utf-8'))
    except error.HTTPError as e:
        try:
            payload = json.loads(e.read().decode('utf-8'))
        except Exception:
            payload = None
        return e.code, payload


def main():
    print(f'>>> Smoke test against {BASE}')
    failed = []

    def check(label, expected, actual_code, payload=None):
        ok = actual_code == expected
        marker = 'OK ' if ok else 'FAIL'
        print(f'  [{marker}] {label}: {actual_code} (expected {expected})')
        if not ok:
            failed.append((label, actual_code, expected, payload))

    # 1. health (no auth)
    code, _ = _req('GET', '/health/')
    check('health', 200, code)

    # 2. anonymous probe on the new RESTful surface — schedules requires auth
    code, _ = _req('GET', '/api/v1/schedules/')
    check('schedules without token = 401', 401, code)

    # 3. login
    code, payload = _req('POST', '/api/v1/auth/login/',
                         body={'username': ADMIN_USER, 'password': ADMIN_PASS})
    check('login', 200, code, payload)
    token = ((payload or {}).get('data') or {}).get('access_token') if payload else None
    if not token:
        print('!!! No access_token; aborting downstream checks.')
        sys.exit(1)

    # 4. auth/me
    code, _ = _req('GET', '/api/v1/auth/me/', token=token)
    check('auth/me', 200, code)

    # 5-7. core data lists
    for path in ('/api/v1/datasources/', '/api/v1/etl-flows/', '/api/v1/dashboards/'):
        code, _ = _req('GET', path, token=token)
        check(path, 200, code)

    # 8. schedules
    code, _ = _req('GET', '/api/v1/schedules/', token=token)
    check('/api/v1/schedules/', 200, code)

    # 9. notifications/channels
    code, _ = _req('GET', '/api/v1/notifications/channels/', token=token)
    check('/api/v1/notifications/channels/', 200, code)

    # 10. analysis/overview
    code, _ = _req('GET', '/api/v1/analysis/overview/', token=token)
    check('/api/v1/analysis/overview/', 200, code)

    # 11. monitoring/health
    code, _ = _req('GET', '/api/v1/monitoring/health/', token=token)
    check('/api/v1/monitoring/health/', 200, code)

    # 12. security/me
    code, _ = _req('GET', '/api/v1/security/me/', token=token)
    check('/api/v1/security/me/', 200, code)

    # 13. B-12 read-only surface
    code, _ = _req('GET', '/api/v1/data/templates/library/', token=token)
    check('/api/v1/data/templates/library/', 200, code)

    code, payload = _req('GET', '/api/v1/dashboards/', token=token)
    items = (((payload or {}).get('data') or {}).get('items') or []) if payload else []
    if items:
        db_id = items[0]['id']
        code, _ = _req('GET', f'/api/v1/dashboards/{db_id}/versions/', token=token)
        check(f'/api/v1/dashboards/{db_id}/versions/', 200, code)
        code, _ = _req('GET', f'/api/v1/dashboards/{db_id}/exports/', token=token)
        check(f'/api/v1/dashboards/{db_id}/exports/', 200, code)
        code, _ = _req('GET', f'/api/v1/dashboards/{db_id}/shares/', token=token)
        check(f'/api/v1/dashboards/{db_id}/shares/', 200, code)

    # 14. swagger
    try:
        resp = request.urlopen(BASE + '/api/docs/swagger/', timeout=10)
        check('swagger', 200, resp.getcode())
    except error.HTTPError as e:
        check('swagger', 200, e.code)

    print()
    if failed:
        print(f'FAILED ({len(failed)}):')
        for label, got, want, _ in failed:
            print(f'  - {label}: got {got}, expected {want}')
        sys.exit(1)
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()
