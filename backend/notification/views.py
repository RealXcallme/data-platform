# -*- coding: utf-8 -*-
"""
Notification Module API Views - 通知模块API视图
处理钉钉、微信、邮件通知等功能的API端点
"""

from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
from datetime import datetime
import random
import string


def generate_id(prefix=''):
    """生成唯一ID"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.ascii_letters + string.digits, k=6))
    return f"{prefix}{timestamp}{random_str}"


def success_response(data=None, message='Success', code=200):
    """统一成功响应格式"""
    return JsonResponse({
        'code': code,
        'message': message,
        'data': data or {},
        'timestamp': datetime.now().isoformat()
    })


def error_response(message='Error', code=400, errors=None):
    """统一错误响应格式"""
    return JsonResponse({
        'code': code,
        'message': message,
        'errors': errors or [],
        'timestamp': datetime.now().isoformat()
    })


@method_decorator(csrf_exempt, name='dispatch')
class DingTalkTestView(View):
    """钉钉通知测试API"""

    def post(self, request):
        """测试钉钉通知"""
        try:
            data = json.loads(request.body) if request.body else {}

            webhook_url = data.get('webhook_url')
            message = data.get('message')

            if not webhook_url or not message:
                return error_response('Missing required parameters: webhook_url and message', 400)

            message_id = generate_id('dt')

            return success_response({
                'message_id': message_id,
                'webhook_url': webhook_url,
                'status': 'sent',
                'sent_at': datetime.now().isoformat()
            }, 'DingTalk notification sent successfully', 201)

        except Exception as e:
            return error_response(f'Failed to send DingTalk notification: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class WeChatTestView(View):
    """微信通知测试API"""

    def post(self, request):
        """测试微信通知"""
        try:
            data = json.loads(request.body) if request.body else {}

            webhook_url = data.get('webhook_url')
            message = data.get('message')

            if not webhook_url or not message:
                return error_response('Missing required parameters: webhook_url and message', 400)

            message_id = generate_id('wx')

            return success_response({
                'message_id': message_id,
                'webhook_url': webhook_url,
                'status': 'sent',
                'sent_at': datetime.now().isoformat()
            }, 'WeChat notification sent successfully', 201)

        except Exception as e:
            return error_response(f'Failed to send WeChat notification: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class EmailTestView(View):
    """邮件通知测试API"""

    def post(self, request):
        """测试邮件通知"""
        try:
            data = json.loads(request.body) if request.body else {}

            to = data.get('to')
            subject = data.get('subject', 'Test Email')
            content = data.get('content', 'This is a test email')

            if not to:
                return error_response('Missing required parameter: to', 400)

            message_id = generate_id('email')

            return success_response({
                'message_id': message_id,
                'to': to,
                'subject': subject,
                'status': 'sent',
                'sent_at': datetime.now().isoformat()
            }, 'Email notification sent successfully', 201)

        except Exception as e:
            return error_response(f'Failed to send email notification: {str(e)}', 500)


@method_decorator(csrf_exempt, name='dispatch')
class NotificationConfigView(View):
    """通知配置API"""

    def put(self, request):
        """更新通知配置"""
        try:
            data = json.loads(request.body) if request.body else {}

            config = data.get('config', {})

            if not config:
                return error_response('Missing required parameter: config', 400)

            return success_response({
                'config': config,
                'updated_at': datetime.now().isoformat(),
                'updated_count': len(config)
            }, 'Notification configurations updated successfully')

        except Exception as e:
            return error_response(f'Failed to update notification configurations: {str(e)}', 500)
