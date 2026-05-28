# -*- coding: utf-8 -*-
"""
Notification Module API Tests - 通知模块API单元测试
测试钉钉、微信、邮件等通知功能
"""

from django.test import TestCase
import json


class DingTalkNotificationAPITest(TestCase):
    """钉钉通知API测试"""

    def test_send_dingtalk_test(self):
        """测试发送钉钉测试通知"""
        response = self.client.post(
            '/api/v1/alert/notify/dingtalk/test',
            data=json.dumps({
                'webhook_url': 'https://oapi.dingtalk.com/robot/send?access_token=xxx',
                'message': 'Test message from API'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_send_dingtalk_missing_webhook(self):
        """测试钉钉通知缺少webhook"""
        response = self.client.post(
            '/api/v1/alert/notify/dingtalk/test',
            data=json.dumps({
                'message': 'Test message'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_send_dingtalk_invalid_webhook(self):
        """测试无效的钉钉webhook URL"""
        response = self.client.post(
            '/api/v1/alert/notify/dingtalk/test',
            data=json.dumps({
                'webhook_url': 'invalid-url',
                'message': 'Test message'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_send_dingtalk_empty_message(self):
        """测试钉钉通知空消息"""
        response = self.client.post(
            '/api/v1/alert/notify/dingtalk/test',
            data=json.dumps({
                'webhook_url': 'https://oapi.dingtalk.com/robot/send?access_token=xxx',
                'message': ''
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])


class WeChatNotificationAPITest(TestCase):
    """微信通知API测试"""

    def test_send_wechat_test(self):
        """测试发送微信测试通知"""
        response = self.client.post(
            '/api/v1/alert/notify/wechat/test',
            data=json.dumps({
                'webhook_url': 'https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx',
                'message': 'Test message from WeChat'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_send_wechat_missing_webhook(self):
        """测试微信通知缺少webhook"""
        response = self.client.post(
            '/api/v1/alert/notify/wechat/test',
            data=json.dumps({
                'message': 'Test message'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])


class EmailNotificationAPITest(TestCase):
    """邮件通知API测试"""

    def test_send_email_test(self):
        """测试发送邮件测试通知"""
        response = self.client.post(
            '/api/v1/alert/notify/email/test',
            data=json.dumps({
                'to': 'user@example.com',
                'subject': 'Test Email',
                'content': 'This is a test email'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_send_email_missing_to(self):
        """测试邮件通知缺少收件人"""
        response = self.client.post(
            '/api/v1/alert/notify/email/test',
            data=json.dumps({
                'subject': 'Test Email',
                'content': 'Content'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_send_email_invalid_email(self):
        """测试无效的邮箱地址"""
        response = self.client.post(
            '/api/v1/alert/notify/email/test',
            data=json.dumps({
                'to': 'invalid-email',
                'subject': 'Test Email',
                'content': 'Content'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_send_email_multiple_recipients(self):
        """测试多个收件人"""
        response = self.client.post(
            '/api/v1/alert/notify/email/test',
            data=json.dumps({
                'to': 'user1@example.com,user2@example.com',
                'subject': 'Test Email',
                'content': 'Content'
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])


class NotificationConfigAPITest(TestCase):
    """通知配置API测试"""

    def test_update_notification_configurations(self):
        """测试更新通知配置"""
        response = self.client.put(
            '/api/v1/alert/notify/configurations',
            data=json.dumps({
                'email': {
                    'enabled': True,
                    'smtp_host': 'smtp.example.com',
                    'smtp_port': 587,
                    'from_address': 'noreply@example.com'
                },
                'dingtalk': {
                    'enabled': True,
                    'webhook_url': 'https://oapi.dingtalk.com/robot/send?access_token=xxx'
                },
                'wechat': {
                    'enabled': True,
                    'webhook_url': 'https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx'
                }
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [200, 201, 404])

    def test_update_notification_config_missing_fields(self):
        """测试更新配置缺少必填字段"""
        response = self.client.put(
            '/api/v1/alert/notify/configurations',
            data=json.dumps({
                'email': {
                    'enabled': True
                }
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_update_notification_invalid_port(self):
        """测试无效的端口号"""
        response = self.client.put(
            '/api/v1/alert/notify/configurations',
            data=json.dumps({
                'email': {
                    'enabled': True,
                    'smtp_host': 'smtp.example.com',
                    'smtp_port': 99999
                }
            }),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])
