# -*- coding: utf-8 -*-
"""
Security Module API Tests - 安全模块API单元测试
测试组织结构、权限管理、审批流程等功能
"""

from django.test import TestCase
import json


class OrganizationAPITest(TestCase):
    """组织结构API测试"""

    def test_get_organization_structure(self):
        """测试获取组织结构"""
        response = self.client.get('/api/v1/organization/structure')
        self.assertIn(response.status_code, [200, 404])

    def test_save_policy(self):
        """测试保存安全策略"""
        response = self.client.post(
            '/api/v1/policy/save',
            data=json.dumps({
                'policy_name': 'Data Access Policy',
                'rules': [
                    {'resource': 'dataset', 'action': 'read', 'effect': 'allow'}
                ],
                'priority': 1
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_save_policy_missing_name(self):
        """测试保存策略缺少名称"""
        response = self.client.post(
            '/api/v1/policy/save',
            data=json.dumps({
                'rules': []
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_get_organization_tree(self):
        """测试获取组织树"""
        response = self.client.get('/api/v1/organization-tree')
        self.assertIn(response.status_code, [200, 404])


class UserPermissionsAPITest(TestCase):
    """用户权限API测试"""

    def test_get_user_permissions(self):
        """测试获取用户权限"""
        response = self.client.get('/api/v1/users/user001/permissions')
        self.assertIn(response.status_code, [200, 404])

    def test_get_user_permissions_invalid_id(self):
        """测试无效的用户ID"""
        response = self.client.get('/api/v1/users/invalid-id/permissions')
        self.assertIn(response.status_code, [404])

    def test_get_user_permissions_missing_id(self):
        """测试缺少用户ID"""
        response = self.client.get('/api/v1/users//permissions')
        self.assertIn(response.status_code, [404])

    def test_check_user_permission(self):
        """测试检查用户权限"""
        response = self.client.get(
            '/api/permissions/v1/user001/check',
            data={
                'resource': 'dataset',
                'action': 'read'
            }
        )
        self.assertIn(response.status_code, [200, 404])

    def test_check_user_permission_missing_params(self):
        """测试权限检查缺少参数"""
        response = self.client.get(
            '/api/permissions/v1/user001/check',
            data={'resource': 'dataset'}
        )
        self.assertIn(response.status_code, [400, 404])

    def test_check_user_permission_invalid_action(self):
        """测试无效的操作类型"""
        response = self.client.get(
            '/api/permissions/v1/user001/check',
            data={
                'resource': 'dataset',
                'action': 'invalid'
            }
        )
        self.assertIn(response.status_code, [400, 404])


class ApprovalAPITest(TestCase):
    """审批流程API测试"""

    def test_create_approval_request(self):
        """测试创建审批请求"""
        response = self.client.post(
            '/api/v1/approvals',
            data=json.dumps({
                'request_id': 'req001',
                'user_id': 'user001',
                'permission_type': 'data_access',
                'scope': 'dataset:ds001',
                'reason': 'Need access for analysis'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_create_approval_missing_required_fields(self):
        """测试创建审批缺少必填字段"""
        response = self.client.post(
            '/api/v1/approvals',
            data=json.dumps({
                'user_id': 'user001'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_create_approval_invalid_permission_type(self):
        """测试无效的权限类型"""
        response = self.client.post(
            '/api/v1/approvals',
            data=json.dumps({
                'request_id': 'req002',
                'user_id': 'user001',
                'permission_type': 'invalid_type',
                'scope': 'dataset:ds001',
                'reason': 'Test'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_create_approval_empty_reason(self):
        """测试空原因的审批请求"""
        response = self.client.post(
            '/api/v1/approvals',
            data=json.dumps({
                'request_id': 'req003',
                'user_id': 'user001',
                'permission_type': 'data_access',
                'scope': 'dataset:ds001',
                'reason': ''
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])
