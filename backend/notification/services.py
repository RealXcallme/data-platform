# -*- coding: utf-8 -*-
"""Notification dispatch — email/dingtalk/wechat/webhook.

V1.0：邮件走 Django EMAIL_BACKEND（默认 console，无需 SMTP）；
其余渠道执行 HTTP POST，错误不抛出，写 NotificationRecord。
"""
import json
import logging
from datetime import datetime, timezone

import requests
from django.core.mail import send_mail
from django.conf import settings

from .models import NotificationChannel, NotificationRecord

logger = logging.getLogger('api')


def _send_email(channel, recipient, subject, content):
    from_addr = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@localhost')
    if channel and channel.config.get('from'):
        from_addr = channel.config['from']
    send_mail(subject or '(no subject)', content or '', from_addr,
              [r.strip() for r in recipient.split(',') if r.strip()],
              fail_silently=False)


def _post_webhook(url, payload, timeout=5):
    resp = requests.post(url, json=payload, timeout=timeout)
    resp.raise_for_status()


def _send_dingtalk(channel, content):
    url = (channel.config or {}).get('webhook_url')
    if not url:
        raise ValueError('webhook_url missing in channel config')
    _post_webhook(url, {'msgtype': 'text', 'text': {'content': content}})


def _send_wechat(channel, content):
    url = (channel.config or {}).get('webhook_url')
    if not url:
        raise ValueError('webhook_url missing in channel config')
    _post_webhook(url, {'msgtype': 'text', 'text': {'content': content}})


def _send_generic_webhook(channel, payload):
    url = (channel.config or {}).get('webhook_url')
    if not url:
        raise ValueError('webhook_url missing in channel config')
    _post_webhook(url, payload)


def send(channel, recipient='', subject='', content=''):
    """统一发送入口；写 NotificationRecord 后返回。

    channel 可以是已持久化的 NotificationChannel，或临时未保存对象（pk is None）。
    临时对象时 record.channel 会留空，仅记录 channel_type。
    """
    persisted_channel = channel if (channel and channel.pk) else None
    record = NotificationRecord.objects.create(
        channel=persisted_channel,
        channel_type=channel.channel_type if channel else '',
        recipient=recipient, subject=subject, content=content,
        status='pending',
    )
    try:
        ctype = channel.channel_type
        if ctype == 'email':
            _send_email(channel, recipient, subject, content)
        elif ctype == 'dingtalk':
            _send_dingtalk(channel, content or subject)
        elif ctype == 'wechat':
            _send_wechat(channel, content or subject)
        elif ctype == 'webhook':
            _send_generic_webhook(channel, {
                'subject': subject, 'content': content, 'recipient': recipient,
            })
        else:
            raise ValueError(f'Unknown channel type: {ctype}')
        record.status = 'sent'
        record.sent_at = datetime.now(timezone.utc)
        record.save(update_fields=['status', 'sent_at'])
    except Exception as e:
        logger.exception('Notification send failed (channel=%s)', getattr(channel, 'id', None))
        record.status = 'failed'
        record.error = str(e)[:1000]
        record.save(update_fields=['status', 'error'])
    return record
