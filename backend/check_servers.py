# -*- coding: utf-8 -*-
"""
Server Status Checker - 服务器状态检查
"""

import requests
import time

def check_server(url, name, timeout=3):
    """检查服务器是否响应"""
    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code in [200, 404]:
            print(f"[OK] {name} is responding")
            return True
        else:
            print(f"[WARN] {name} returned status: {response.status_code}")
            return True
    except requests.exceptions.ConnectionError:
        print(f"[FAIL] {name} is not responding")
        return False
    except requests.exceptions.Timeout:
        print(f"[WARN] {name} timed out")
        return False
    except Exception as e:
        print(f"[ERROR] {name} error: {str(e)}")
        return False

def check_api(url, name, timeout=3):
    """检查API端点"""
    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code == 200:
            print(f"[OK] {name} API success")
            try:
                data = response.json()
                print(f"     Response: {str(data)[:100]}...")
            except:
                pass
            return True
        elif response.status_code == 404:
            print(f"[WARN] {name} returned 404 (endpoint not found)")
            return True
        else:
            print(f"[FAIL] {name} returned: {response.status_code}")
            return False
    except Exception as e:
        print(f"[ERROR] {name} error: {str(e)}")
        return False

def main():
    print("=" * 70)
    print("  Data Management Platform - Server Status Check")
    print("=" * 70)
    print()

    backend_url = "http://localhost:8000"
    frontend_url = "http://localhost:8081"

    # Check servers
    print("[CHECK 1] Backend Server")
    backend_ok = check_server(backend_url, "Backend")

    print()
    print("[CHECK 2] Frontend Server")
    frontend_ok = check_server(frontend_url, "Frontend")

    print()
    print("[CHECK 3] Backend API Endpoints")

    if backend_ok:
        # Test announcements API
        check_api(f"{backend_url}/api/v1/announcements/list",
                 "Announcements List")

        # Test audit API
        check_api(f"{backend_url}/api/v1/audit/logs",
                 "Audit Logs")

        # Test permissions API
        check_api(f"{backend_url}/api/v1/permissions/check?user_id=1&resource=test",
                 "Permissions Check")

        # Test orchestration API
        check_api(f"{backend_url}/api/v1/orchestration/workflows",
                 "Orchestration Workflows")

        # Test execution API
        check_api(f"{backend_url}/api/v1/execution/tasks",
                 "Execution Tasks")

    print()
    print("[CHECK 4] Frontend Proxy")

    if frontend_ok:
        # Test proxy to backend
        check_api(f"{frontend_url}/api/v1/announcements/list",
                 "Frontend Proxy to Backend")

    print()
    print("=" * 70)
    print("  Summary")
    print("=" * 70)

    if backend_ok and frontend_ok:
        print()
        print("[SUCCESS] Both servers are running!")
        print()
        print("Access URLs:")
        print(f"  - Frontend: {frontend_url}")
        print(f"  - Backend:  {backend_url}")
        print(f"  - Admin:    {backend_url}/admin/")
        print()
        print("Next steps:")
        print("  1. Open browser to: http://localhost:8081")
        print("  2. Open DevTools (F12) -> Console")
        print("  3. Check for errors")
        print("  4. Refresh the page")
    else:
        print()
        print("[WARNING] Some servers are not running")
        print()
        if not backend_ok:
            print("Please start backend:")
            print("  cd E:\\002project\\007programe\\002data\\backend")
            print("  python manage.py runserver 8000")
        if not frontend_ok:
            print()
            print("Please start frontend:")
            print("  cd E:\\002project\\007programe\\002data\\frontend")
            print("  npm run dev")

    print()
    print("=" * 70)

if __name__ == '__main__':
    main()
