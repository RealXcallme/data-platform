from django.db import models
from django.contrib.auth.models import User


class NotificationChannel(models.Model):
    CHANNEL_TYPE_CHOICES = (
        ('email', 'Email (SMTP)'),
        ('dingtalk', 'DingTalk Webhook'),
        ('wechat', 'WeChat Work Webhook'),
        ('webhook', 'Generic Webhook'),
    )
    STATUS_CHOICES = (
        ('enabled', 'enabled'),
        ('disabled', 'disabled'),
    )

    name = models.CharField(max_length=200)
    channel_type = models.CharField(max_length=32, choices=CHANNEL_TYPE_CHOICES)
    config = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='enabled')
    description = models.TextField(blank=True, default='')
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='notification_channels')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.channel_type})'


class NotificationRecord(models.Model):
    STATUS_CHOICES = (
        ('pending', 'pending'),
        ('sent', 'sent'),
        ('failed', 'failed'),
    )

    channel = models.ForeignKey(NotificationChannel, null=True, blank=True,
                                on_delete=models.SET_NULL, related_name='records')
    channel_type = models.CharField(max_length=32, blank=True, default='')
    recipient = models.CharField(max_length=500, blank=True, default='')
    subject = models.CharField(max_length=500, blank=True, default='')
    content = models.TextField(blank=True, default='')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='pending')
    error = models.TextField(blank=True, default='')
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
