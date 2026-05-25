# -*- coding: utf-8 -*-
"""
Quick Test Script for Collaboration API
快速测试协作模块API的脚本
"""

import requests
import json

def test_collaboration_api():
    """测试协作模块的所有API端点"""

    base_url = "http://localhost:8000"
    passed = 0
    failed = 0

    print("=" * 70)
    print("  Collaboration API Quick Test")
    print("=" * 70)
    print()

    # Test 1: Get Current User
    print("[TEST 1] GET /api/current-user")
    try:
        response = requests.get(f"{base_url}/api/current-user", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"    [OK] Status: {response.status_code}")
            print(f"    [OK] User ID: {data.get('data', {}).get('id', 'N/A')}")
            passed += 1
        else:
            print(f"    [FAIL] Status: {response.status_code}")
            failed += 1
    except Exception as e:
        print(f"    [ERROR] {str(e)}")
        failed += 1

    # Test 2: Get Users List
    print("\n[TEST 2] GET /api/users")
    try:
        response = requests.get(f"{base_url}/api/users", timeout=5)
        if response.status_code == 200:
            data = response.json()
            users = data.get('data', {}).get('users', [])
            print(f"    [OK] Status: {response.status_code}")
            print(f"    [OK] Users count: {len(users)}")
            passed += 1
        else:
            print(f"    [FAIL] Status: {response.status_code}")
            failed += 1
    except Exception as e:
        print(f"    [ERROR] {str(e)}")
        failed += 1

    # Test 3: Get Comments Thread
    print("\n[TEST 3] GET /api/comments/thread/thread001")
    try:
        response = requests.get(f"{base_url}/api/comments/thread/thread001", timeout=5)
        if response.status_code == 200:
            data = response.json()
            comments = data.get('data', {}).get('comments', [])
            print(f"    [OK] Status: {response.status_code}")
            print(f"    [OK] Comments count: {len(comments)}")
            passed += 1
        else:
            print(f"    [FAIL] Status: {response.status_code}")
            failed += 1
    except Exception as e:
        print(f"    [ERROR] {str(e)}")
        failed += 1

    # Test 4: Create Comment
    print("\n[TEST 4] POST /api/comments")
    try:
        payload = {
            'content': 'This is a test comment',
            'thread_id': 'thread001',
            'user_id': '10001',
            'username': 'admin',
            'display_name': 'Administrator'
        }
        response = requests.post(f"{base_url}/api/comments", json=payload, timeout=5)
        if response.status_code == 201:
            data = response.json()
            comment_id = data.get('data', {}).get('id', 'N/A')
            print(f"    [OK] Status: {response.status_code}")
            print(f"    [OK] Comment ID: {comment_id}")
            passed += 1
        else:
            print(f"    [FAIL] Status: {response.status_code}")
            failed += 1
    except Exception as e:
        print(f"    [ERROR] {str(e)}")
        failed += 1

    # Test 5: Get Project Permissions
    print("\n[TEST 5] GET /api/projects/proj001/permissions")
    try:
        response = requests.get(f"{base_url}/api/projects/proj001/permissions", timeout=5)
        if response.status_code == 200:
            data = response.json()
            project_id = data.get('data', {}).get('project_id', 'N/A')
            print(f"    [OK] Status: {response.status_code}")
            print(f"    [OK] Project ID: {project_id}")
            passed += 1
        else:
            print(f"    [FAIL] Status: {response.status_code}")
            failed += 1
    except Exception as e:
        print(f"    [ERROR] {str(e)}")
        failed += 1

    # Test 6: Create Share
    print("\n[TEST 6] POST /api/share/create")
    try:
        payload = {
            'type': 'dataset',
            'resource_id': 'ds001',
            'resource_name': 'Test Dataset',
            'user_id': '10001',
            'shared_with': [{'id': '10002', 'username': 'user1'}],
            'permissions': ['read']
        }
        response = requests.post(f"{base_url}/api/share/create", json=payload, timeout=5)
        if response.status_code == 201:
            data = response.json()
            share_id = data.get('data', {}).get('id', 'N/A')
            print(f"    [OK] Status: {response.status_code}")
            print(f"    [OK] Share ID: {share_id}")
            passed += 1
        else:
            print(f"    [FAIL] Status: {response.status_code}")
            failed += 1
    except Exception as e:
        print(f"    [ERROR] {str(e)}")
        failed += 1

    # Summary
    print("\n" + "=" * 70)
    print("  Test Summary")
    print("=" * 70)
    print(f"\n  Total Tests: {passed + failed}")
    print(f"  Passed: {passed}")
    print(f"  Failed: {failed}")

    if failed == 0:
        print("\n  [SUCCESS] All tests passed!")
    else:
        print(f"\n  [WARNING] {failed} test(s) failed")

    print("\n" + "=" * 70)

if __name__ == '__main__':
    test_collaboration_api()
