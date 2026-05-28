# -*- coding: utf-8 -*-
"""
API端点测试脚本
测试所有已实现的后端API端点
"""

import requests
import json
from datetime import datetime

class APITester:
    def __init__(self, base_url='http://localhost:8000'):
        self.base_url = base_url
        self.results = []

    def test_endpoint(self, method, endpoint, data=None, params=None, description=''):
        """测试单个API端点"""
        url = f"{self.base_url}{endpoint}"
        result = {
            'method': method,
            'endpoint': endpoint,
            'description': description,
            'timestamp': datetime.now().isoformat()
        }

        try:
            if method == 'GET':
                response = requests.get(url, params=params, timeout=5)
            elif method == 'POST':
                response = requests.post(url, json=data, timeout=5)
            elif method == 'PUT':
                response = requests.put(url, json=data, timeout=5)
            elif method == 'DELETE':
                response = requests.delete(url, timeout=5)
            else:
                result['status'] = 'ERROR'
                result['message'] = f'Unsupported method: {method}'
                return result

            result['status_code'] = response.status_code
            result['success'] = response.ok

            if response.ok:
                try:
                    result['response'] = response.json()
                except:
                    result['response'] = response.text[:200]
                result['status'] = 'PASS'
                result['message'] = 'Success'
            else:
                result['status'] = 'FAIL'
                result['message'] = f'HTTP {response.status_code}'
                try:
                    result['error'] = response.json()
                except:
                    result['error'] = response.text[:200]

        except requests.exceptions.ConnectionError:
            result['status'] = 'ERROR'
            result['message'] = 'Connection failed - server not running'
            result['success'] = False
        except requests.exceptions.Timeout:
            result['status'] = 'ERROR'
            result['message'] = 'Request timeout'
            result['success'] = False
        except Exception as e:
            result['status'] = 'ERROR'
            result['message'] = str(e)
            result['success'] = False

        self.results.append(result)
        return result

    def print_results(self):
        """打印测试结果"""
        print("\n" + "=" * 80)
        print("API测试报告")
        print("=" * 80)

        passed = sum(1 for r in self.results if r['status'] == 'PASS')
        failed = sum(1 for r in self.results if r['status'] == 'FAIL')
        errors = sum(1 for r in self.results if r['status'] == 'ERROR')

        print(f"\n总计: {len(self.results)} | 通过: {passed} | 失败: {failed} | 错误: {errors}\n")

        for result in self.results:
            status_icon = '✓' if result['status'] == 'PASS' else '✗' if result['status'] == 'FAIL' else '!'
            print(f"{status_icon} [{result['method']}] {result['endpoint']}")
            print(f"  描述: {result['description']}")
            print(f"  状态: {result['status']} - {result['message']}")
            if 'status_code' in result:
                print(f"  HTTP状态码: {result['status_code']}")
            if 'response' in result and result['response']:
                print(f"  响应: {json.dumps(result['response'], indent=2, ensure_ascii=False)[:300]}")
            print()

        print("=" * 80)
        return passed, failed, errors

def main():
    tester = APITester('http://localhost:8000')

    # 测试公告模块
    print("\n正在测试公告模块...")
    tester.test_endpoint('GET', '/api/v1/announcements/list',
                        description='获取公告列表')
    tester.test_endpoint('POST', '/api/v1/announcements/',
                        data={'title': '测试公告', 'content': '测试内容'},
                        description='创建公告')

    # 测试审计模块
    print("正在测试审计模块...")
    tester.test_endpoint('GET', '/api/v1/audit/logs',
                        description='获取审计日志')
    tester.test_endpoint('POST', '/api/v1/audit/create',
                        data={'action': 'test', 'user': 'admin'},
                        description='创建审计日志')

    # 测试执行模块
    print("正在测试执行模块...")
    tester.test_endpoint('GET', '/api/v1/execution/tasks',
                        description='获取执行任务')
    tester.test_endpoint('POST', '/api/v1/execution/create',
                        data={'name': 'test_task'},
                        description='创建执行任务')

    # 测试编排模块
    print("正在测试编排模块...")
    tester.test_endpoint('GET', '/api/v1/orchestration/workflows',
                        description='获取工作流列表')
    tester.test_endpoint('POST', '/api/v1/orchestration/workflows/create',
                        data={'name': 'test_workflow'},
                        description='创建工作流')

    # 测试权限模块
    print("正在测试权限模块...")
    tester.test_endpoint('GET', '/api/v1/permissions/check',
                        params={'user_id': '1', 'resource': 'test'},
                        description='检查权限')
    tester.test_endpoint('GET', '/api/v1/permissions/preview',
                        params={'role': 'admin'},
                        description='权限预览')

    # 打印结果
    passed, failed, errors = tester.print_results()

    # 保存结果到文件
    output_file = 'api_test_results.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(tester.results, f, indent=2, ensure_ascii=False)
    print(f"\n详细结果已保存到: {output_file}")

    return passed, failed, errors

if __name__ == '__main__':
    main()
