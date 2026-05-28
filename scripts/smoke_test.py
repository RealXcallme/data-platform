#!/usr/bin/env python3
"""生产环境冒烟测试（部署后运行）"""

import os
import sys
import requests

BASE = os.environ.get('SMOKE_BASE_URL', 'http://localhost:80')
ADMIN_USER = os.environ.get('SMOKE_ADMIN_USER')
ADMIN_PASS = os.environ.get('SMOKE_ADMIN_PASS')
TIMEOUT = int(os.environ.get('SMOKE_TIMEOUT', '10'))

EXIT = 0


def fail(name, detail=''):
    global EXIT
    EXIT += 1
    print(f'  FAIL  {name}  {detail}')


def ok(name):
    print(f'  OK    {name}')


# ---------- core ----------
print('\n[core]')

try:
    resp = requests.get(f'{BASE}/health/', timeout=TIMEOUT)
    if resp.status_code == 200 and resp.json().get('status') == 'ok':
        ok('health endpoint')
    else:
        fail('health endpoint', f'status={resp.status_code}')
except Exception as e:
    fail('health endpoint', e)

# ---------- frontend ----------
print('\n[frontend]')
for path in ['/', '/dashboard', '/datasources', '/etl-flows', '/workspaces']:
    try:
        resp = requests.get(f'{BASE}{path}', timeout=TIMEOUT)
        if resp.status_code == 200:
            ok(path)
        else:
            fail(path, f'status={resp.status_code}')
    except Exception as e:
        fail(path, e)

# ---------- api ----------
print('\n[api (anonymous)]')

# login
if ADMIN_USER and ADMIN_PASS:
    try:
        resp = requests.post(
            f'{BASE}/api/v1/auth/login/',
            json={'username': ADMIN_USER, 'password': ADMIN_PASS},
            timeout=TIMEOUT,
        )
        if resp.status_code == 200 and 'access_token' in resp.json().get('data', {}):
            ok('login')
            token = resp.json()['data']['access_token']
        else:
            fail('login', f'status={resp.status_code}')
            token = None
    except Exception as e:
        fail('login', e)
        token = None

    # jwt auth
    if token:
        try:
            resp = requests.get(
                f'{BASE}/api/v1/auth/me/',
                headers={'Authorization': f'Bearer {token}'},
                timeout=TIMEOUT,
            )
            if resp.status_code == 200:
                ok('/me/ (JWT)')
            else:
                fail('/me/ (JWT)', f'status={resp.status_code}')
        except Exception as e:
            fail('/me/ (JWT)', e)

    # 401 on protected endpoint
    try:
        resp = requests.get(f'{BASE}/api/v1/datasources/', timeout=TIMEOUT)
        if resp.status_code == 401:
            ok('/datasources/ no-auth → 401')
        else:
            fail('/datasources/ no-auth', f'expected 401 got {resp.status_code}')
    except Exception as e:
        fail('/datasources/ no-auth', e)
else:
    print('  SKIP  SMOKE_ADMIN_USER/PASS not set')
    print(f'  Usage: SMOKE_ADMIN_USER=admin SMOKE_ADMIN_PASS=xxx python {sys.argv[0]}')

# api docs disabled
try:
    resp = requests.get(f'{BASE}/api/docs/swagger/', timeout=TIMEOUT)
    if resp.status_code in (404, 403):
        ok('api-docs disabled')
    else:
        fail('api-docs', f'expected 404/403 got {resp.status_code}')
except Exception as e:
    fail('api-docs', e)

print()
if EXIT:
    print(f'{EXIT} check(s) FAILED')
else:
    print('All checks PASSED')

sys.exit(EXIT)
