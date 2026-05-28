# -*- coding: utf-8 -*-
"""Notification API Views."""
import json
import logging
from datetime import datetime

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from common.response import success_response, error_response, get_json_body
from .models import NotificationChannel, NotificationRecord
from .serializers import NotificationChannelSerializer, NotificationRecordSerializer
from . import services

logger = logging.getLogger('api')


def _legacy_success(data=None, message='Success', code=200):
    return JsonResponse({
        'code': code, 'message': message, 'data': data or {},
        'timestamp': datetime.now().isoformat()
    })


def _legacy_error(message='Error', code=400):
    return JsonResponse({
        'code': code, 'message': message, 'errors': [],
        'timestamp': datetime.now().isoformat()
    }, status=code)


# ============================================================
# 新版 RESTful：channels / records / test-send / send
# ============================================================

class ChannelListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = NotificationChannel.objects.all()
        ctype = request.query_params.get('channel_type')
        if ctype:
            qs = qs.filter(channel_type=ctype)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        total = qs.count()
        items = qs[(page - 1) * page_size: page * page_size]
        return success_response({
            'items': NotificationChannelSerializer(items, many=True).data,
            'total': total, 'page': page, 'page_size': page_size,
        }, request=request)

    def post(self, request):
        serializer = NotificationChannelSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response('参数验证失败', 400, errors=serializer.errors, request=request)
        obj = serializer.save(created_by=request.user if request.user.is_authenticated else None)
        return success_response(NotificationChannelSerializer(obj).data, '创建成功', code=201, request=request)


class ChannelDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, channel_id):
        obj = get_object_or_404(NotificationChannel, pk=channel_id)
        return success_response(NotificationChannelSerializer(obj).data, request=request)

    def put(self, request, channel_id):
        obj = get_object_or_404(NotificationChannel, pk=channel_id)
        serializer = NotificationChannelSerializer(obj, data=request.data, partial=True)
        if not serializer.is_valid():
            return error_response('参数验证失败', 400, errors=serializer.errors, request=request)
        serializer.save()
        return success_response(serializer.data, '更新成功', request=request)

    def delete(self, request, channel_id):
        obj = get_object_or_404(NotificationChannel, pk=channel_id)
        obj.delete()
        return success_response(None, '删除成功', request=request)


class ChannelTestSendView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, channel_id):
        obj = get_object_or_404(NotificationChannel, pk=channel_id)
        data = request.data or {}
        record = services.send(
            channel=obj,
            recipient=data.get('recipient', ''),
            subject=data.get('subject', '[Test] Big Data Platform'),
            content=data.get('content', 'This is a test notification.'),
        )
        return success_response(NotificationRecordSerializer(record).data,
                                '已发送' if record.status == 'sent' else '发送失败',
                                code=200 if record.status == 'sent' else 200,
                                request=request)


class NotificationSendView(APIView):
    """业务侧调用：根据 channel_id 发送一条消息。"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = request.data or {}
        channel_id = data.get('channel_id')
        if not channel_id:
            return error_response('channel_id 必填', 400, request=request)
        channel = get_object_or_404(NotificationChannel, pk=channel_id)
        if channel.status != 'enabled':
            return error_response('该渠道已停用', 400, request=request)
        record = services.send(
            channel=channel,
            recipient=data.get('recipient', ''),
            subject=data.get('subject', ''),
            content=data.get('content', ''),
        )
        return success_response(NotificationRecordSerializer(record).data,
                                '已发送' if record.status == 'sent' else '发送失败',
                                code=201, request=request)


class RecordListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = NotificationRecord.objects.all()
        for f in ('channel', 'channel_type', 'status'):
            v = request.query_params.get(f)
            if v:
                qs = qs.filter(**{f: v})
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        total = qs.count()
        items = qs[(page - 1) * page_size: page * page_size]
        return success_response({
            'items': NotificationRecordSerializer(items, many=True).data,
            'total': total, 'page': page, 'page_size': page_size,
        }, request=request)


# ============================================================
# 旧版兼容：dingtalk/test wechat/test email/test config
# ============================================================

@method_decorator(csrf_exempt, name='dispatch')
class _LegacyTestBase(View):
    channel_type = 'webhook'

    def post(self, request):
        try:
            data = get_json_body(request)
            if self.channel_type in ('dingtalk', 'wechat'):
                webhook = data.get('webhook_url')
                if not webhook:
                    return _legacy_error('Missing required parameters: webhook_url', 400)
                config = {'webhook_url': webhook}
            else:
                config = {}
            tmp = NotificationChannel(
                name=f'_legacy-test-{self.channel_type}',
                channel_type=self.channel_type,
                config=config,
            )
            record = services.send(
                channel=tmp,
                recipient=data.get('to', ''),
                subject=data.get('subject', f'Test {self.channel_type}'),
                content=data.get('message') or data.get('content', 'Test message'),
            )
            return _legacy_success({
                'message_id': record.id,
                'status': record.status,
                'sent_at': record.sent_at.isoformat() if record.sent_at else None,
                'error': record.error,
            }, f'{self.channel_type} notification dispatched', 201)
        except Exception:
            logger.exception('legacy notification test failed')
            return _legacy_error('dispatch failed', 500)


class DingTalkTestView(_LegacyTestBase):
    channel_type = 'dingtalk'


class WeChatTestView(_LegacyTestBase):
    channel_type = 'wechat'


class EmailTestView(_LegacyTestBase):
    channel_type = 'email'

    def post(self, request):
        try:
            data = get_json_body(request)
            to = data.get('to')
            if not to:
                return _legacy_error('Missing required parameter: to', 400)
            tmp = NotificationChannel(
                name='_legacy-test-email', channel_type='email', config={},
            )
            record = services.send(
                channel=tmp, recipient=to,
                subject=data.get('subject', 'Test Email'),
                content=data.get('content', 'This is a test email'),
            )
            return _legacy_success({
                'message_id': record.id, 'to': to,
                'subject': record.subject, 'status': record.status,
                'sent_at': record.sent_at.isoformat() if record.sent_at else None,
                'error': record.error,
            }, 'Email notification dispatched', 201)
        except Exception:
            logger.exception('legacy email test failed')
            return _legacy_error('dispatch failed', 500)


@method_decorator(csrf_exempt, name='dispatch')
class NotificationConfigView(View):
    """旧版 PUT /config —— V1.0 仅接受并回显，不真持久化全局配置。"""
    def put(self, request):
        try:
            data = get_json_body(request)
            config = data.get('config', {})
            if not config:
                return _legacy_error('Missing required parameter: config', 400)
            return _legacy_success({
                'config': config,
                'updated_at': datetime.now().isoformat(),
                'updated_count': len(config),
            }, 'Notification configurations updated successfully')
        except Exception:
            logger.exception('legacy config update failed')
            return _legacy_error('update failed', 500)
