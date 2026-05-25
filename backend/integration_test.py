# -*- coding: utf-8 -*-
"""
前后端功能集成测试脚本
测试API调用和功能模块是否正常工作
"""

import requests
import json
from datetime import datetime
import sys

class IntegrationTester:
    def __init__(self):
        self.backend_url = 'http://localhost:8000'
        self.frontend_url = 'http://localhost:8081'
        self.results = []
        self.passed = 0
        self.failed = 0
        self.errors = 0

    def test_backend_connection(self):
        """测试后端服务器连接"""
        print("\n[TEST] 测试后端服务器连接...")
        try:
            response = requests.get(f'{self.backend_url}/', timeout=5)
            if response.status_code == 200:
                print("✅ 后端服务器连接成功")
                self.passed += 1
                return True
            else:
                print(f"❌ 后端返回异常状态码: {response.status_code}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"❌ 后端服务器连接失败: {str(e)}")
            self.errors += 1
            return False

    def test_frontend_connection(self):
        """测试前端服务器连接"""
        print("\n[TEST] 测试前端服务器连接...")
        try:
            response = requests.get(f'{self.frontend_url}/', timeout=5)
            if response.status_code == 200:
                print("✅ 前端服务器连接成功")
                self.passed += 1
                return True
            else:
                print(f"⚠️  前端返回状态码: {response.status_code}")
                self.passed += 1
                return True
        except Exception as e:
            print(f"❌ 前端服务器连接失败: {str(e)}")
            self.errors += 1
            return False

    def test_api_endpoint(self, method, endpoint, description, data=None, params=None):
        """测试单个API端点"""
        print(f"\n[TEST] {description}")
        print(f"  URL: {endpoint}")

        try:
            url = f'{self.backend_url}{endpoint}'

            if method.upper() == 'GET':
                response = requests.get(url, params=params, timeout=5)
            elif method.upper() == 'POST':
                response = requests.post(url, json=data, timeout=5)
            elif method.upper() == 'PUT':
                response = requests.put(url, json=data, timeout=5)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, timeout=5)
            else:
                print(f"❌ 不支持的方法: {method}")
                self.failed += 1
                return False

            if 200 <= response.status_code < 300:
                print(f"✅ 成功 (HTTP {response.status_code})")
                self.passed += 1
                try:
                    result = response.json()
                    print(f"  响应数据: {json.dumps(result, indent=2, ensure_ascii=False)[:200]}...")
                except:
                    pass
                return True
            else:
                print(f"❌ 失败 (HTTP {response.status_code})")
                try:
                    error_data = response.json()
                    print(f"  错误信息: {json.dumps(error_data, indent=2, ensure_ascii=False)}")
                except:
                    print(f"  错误响应: {response.text[:200]}")
                self.failed += 1
                return False

        except requests.exceptions.ConnectionError:
            print(f"❌ 连接失败 - 后端服务器未运行")
            self.errors += 1
            return False
        except requests.exceptions.Timeout:
            print(f"❌ 请求超时")
            self.errors += 1
            return False
        except Exception as e:
            print(f"❌ 测试异常: {str(e)}")
            self.errors += 1
            return False

    def test_proxy_configuration(self):
        """测试前端代理配置"""
        print("\n[TEST] 测试前端代理配置...")

        try:
            url = f'{self.frontend_url}/api/v1/announcements/list'
            print(f"  测试URL: {url}")

            response = requests.get(url, timeout=5)

            if response.status_code == 200:
                print("✅ 代理配置正确，API请求成功")
                self.passed += 1
                return True
            elif response.status_code == 404:
                print("⚠️  代理工作正常，但API端点不存在 (404)")
                self.failed += 1
                return False
            else:
                print(f"❌ 代理配置可能有问题 (HTTP {response.status_code})")
                self.failed += 1
                return False

        except Exception as e:
            print(f"❌ 代理测试失败: {str(e)}")
            self.errors += 1
            return False

    def run_all_tests(self):
        """运行所有测试"""
        print("=" * 80)
        print("  Data Management Platform - 前后端集成测试")
        print("=" * 80)
        print(f"\n测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"后端地址: {self.backend_url}")
        print(f"前端地址: {self.frontend_url}")

        # 基础连接测试
        print("\n" + "=" * 80)
        print("  阶段1: 基础连接测试")
        print("=" * 80)

        self.test_backend_connection()
        self.test_frontend_connection()

        # API端点测试
        print("\n" + "=" * 80)
        print("  阶段2: 后端API端点测试")
        print("=" * 80)

        # 公告模块
        self.test_api_endpoint('GET', '/api/v1/announcements/list',
                              '获取公告列表')
        self.test_api_endpoint('POST', '/api/v1/announcements/',
                              '创建公告', data={'title': 'Test', 'content': 'Test content'})

        # 审计模块
        self.test_api_endpoint('GET', '/api/v1/audit/logs',
                              '获取审计日志')
        self.test_api_endpoint('POST', '/api/v1/audit/create',
                              '创建审计日志', data={'action': 'test', 'user': 'admin'})

        # 执行模块
        self.test_api_endpoint('GET', '/api/v1/execution/tasks',
                              '获取执行任务')

        # 编排模块
        self.test_api_endpoint('GET', '/api/v1/orchestration/workflows',
                              '获取工作流列表')

        # 权限模块
        self.test_api_endpoint('GET', '/api/v1/permissions/check',
                              '检查权限', params={'user_id': '1', 'resource': 'test'})

        # 代理测试
        print("\n" + "=" * 80)
        print("  阶段3: 前端代理测试")
        print("=" * 80)

        self.test_proxy_configuration()

        # 打印结果
        self.print_results()

        return self.passed, self.failed, self.errors

    def print_results(self):
        """打印测试结果"""
        print("\n" + "=" * 80)
        print("  测试结果汇总")
        print("=" * 80)
        print(f"\n  总计: {self.passed + self.failed + self.errors} 个测试")
        print(f"  ✅ 通过: {self.passed} 个")
        print(f"  ❌ 失败: {self.failed} 个")
        print(f"  ⚠️  错误: {self.errors} 个")

        if self.failed + self.errors == 0:
            print("\n🎉 所有测试通过！")
        elif self.failed < 3:
            print("\n✅ 大部分测试通过，有少量失败可接受")
        else:
            print("\n⚠️  有较多测试失败，请检查配置")

        print("\n" + "=" * 80)

def main():
    tester = IntegrationTester()
    passed, failed, errors = tester.run_all_tests()

    # 保存结果到文件
    result_data = {
        'timestamp': datetime.now().isoformat(),
        'backend_url': tester.backend_url,
        'frontend_url': tester.frontend_url,
        'summary': {
            'total': passed + failed + errors,
            'passed': passed,
            'failed': failed,
            'errors': errors
        }
    }

    with open('integration_test_results.json', 'w', encoding='utf-8') as f:
        json.dump(result_data, f, indent=2, ensure_ascii=False)

    print("\n详细结果已保存到: integration_test_results.json")

    # 返回退出码
    if errors > 0:
        sys.exit(1)
    elif failed > 0:
        sys.exit(2)
    else:
        sys.exit(0)

if __name__ == '__main__':
    main()
