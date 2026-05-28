# -*- coding: utf-8 -*-
"""
Simple Integration Test Script
"""

import requests
import json
from datetime import datetime

def test_servers():
    backend_url = 'http://localhost:8000'
    frontend_url = 'http://localhost:8081'

    print("=" * 80)
    print("  Data Management Platform - Integration Test")
    print("=" * 80)
    print(f"\nTest Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Test 1: Backend connection
    print("[TEST 1] Backend Server Connection...")
    try:
        response = requests.get(backend_url + '/', timeout=5)
        if response.status_code == 200:
            print("    [OK] Backend server is running")
            backend_ok = True
        else:
            print(f"    [WARNING] Backend returned status: {response.status_code}")
            backend_ok = True
    except Exception as e:
        print(f"    [ERROR] Backend connection failed: {str(e)}")
        backend_ok = False

    # Test 2: Frontend connection
    print("\n[TEST 2] Frontend Server Connection...")
    try:
        response = requests.get(frontend_url + '/', timeout=5)
        if response.status_code == 200:
            print("    [OK] Frontend server is running")
            frontend_ok = True
        else:
            print(f"    [WARNING] Frontend returned status: {response.status_code}")
            frontend_ok = True
    except Exception as e:
        print(f"    [ERROR] Frontend connection failed: {str(e)}")
        frontend_ok = False

    # Test 3: API Announcements List
    print("\n[TEST 3] API - Announcements List...")
    if backend_ok:
        try:
            response = requests.get(backend_url + '/api/v1/announcements/list', timeout=5)
            if response.status_code == 200:
                print("    [OK] GET /api/v1/announcements/list - Success")
                api_ok_1 = True
            else:
                print(f"    [FAIL] GET /api/v1/announcements/list - HTTP {response.status_code}")
                api_ok_1 = False
        except Exception as e:
            print(f"    [ERROR] {str(e)}")
            api_ok_1 = False
    else:
        print("    [SKIP] Backend not available")
        api_ok_1 = False

    # Test 4: API Audit Logs
    print("\n[TEST 4] API - Audit Logs...")
    if backend_ok:
        try:
            response = requests.get(backend_url + '/api/v1/audit/logs', timeout=5)
            if response.status_code == 200:
                print("    [OK] GET /api/v1/audit/logs - Success")
                api_ok_2 = True
            else:
                print(f"    [FAIL] GET /api/v1/audit/logs - HTTP {response.status_code}")
                api_ok_2 = False
        except Exception as e:
            print(f"    [ERROR] {str(e)}")
            api_ok_2 = False
    else:
        print("    [SKIP] Backend not available")
        api_ok_2 = False

    # Test 5: API Permissions Check
    print("\n[TEST 5] API - Permissions Check...")
    if backend_ok:
        try:
            response = requests.get(
                backend_url + '/api/v1/permissions/check',
                params={'user_id': '1', 'resource': 'test'},
                timeout=5
            )
            if response.status_code == 200:
                print("    [OK] GET /api/v1/permissions/check - Success")
                api_ok_3 = True
            else:
                print(f"    [FAIL] GET /api/v1/permissions/check - HTTP {response.status_code}")
                api_ok_3 = False
        except Exception as e:
            print(f"    [ERROR] {str(e)}")
            api_ok_3 = False
    else:
        print("    [SKIP] Backend not available")
        api_ok_3 = False

    # Test 6: Frontend Proxy
    print("\n[TEST 6] Frontend Proxy Configuration...")
    if frontend_ok:
        try:
            response = requests.get(frontend_url + '/api/v1/announcements/list', timeout=5)
            if response.status_code == 200:
                print("    [OK] Proxy working correctly")
                proxy_ok = True
            elif response.status_code == 404:
                print("    [WARNING] Proxy working but endpoint not found (404)")
                proxy_ok = True
            else:
                print(f"    [FAIL] Proxy returned HTTP {response.status_code}")
                proxy_ok = False
        except Exception as e:
            print(f"    [ERROR] {str(e)}")
            proxy_ok = False
    else:
        print("    [SKIP] Frontend not available")
        proxy_ok = False

    # Summary
    print("\n" + "=" * 80)
    print("  Test Summary")
    print("=" * 80)

    total = 6
    passed = sum([backend_ok, frontend_ok, api_ok_1, api_ok_2, api_ok_3, proxy_ok])

    print(f"\n  Total Tests: {total}")
    print(f"  Passed: {passed}")
    print(f"  Failed: {total - passed}")

    if backend_ok and frontend_ok:
        print("\n  [SUCCESS] Both servers are running!")
        print(f"  - Backend: {backend_url}")
        print(f"  - Frontend: {frontend_url}")
        print("\n  You can access the application at:")
        print(f"  - Frontend: http://localhost:8081/")
        print(f"  - Backend:  http://localhost:8000/")
    else:
        print("\n  [WARNING] Some servers are not running")

    print("\n" + "=" * 80)

    # Save results
    results = {
        'timestamp': datetime.now().isoformat(),
        'tests': {
            'backend': backend_ok,
            'frontend': frontend_ok,
            'api_announcements': api_ok_1,
            'api_audit': api_ok_2,
            'api_permissions': api_ok_3,
            'proxy': proxy_ok
        },
        'summary': {
            'total': total,
            'passed': passed,
            'failed': total - passed
        }
    }

    with open('simple_test_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print("\nResults saved to: simple_test_results.json")

if __name__ == '__main__':
    test_servers()
