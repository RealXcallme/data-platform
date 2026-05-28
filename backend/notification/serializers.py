from rest_framework import serializers
from .models import NotificationChannel, NotificationRecord


class NotificationChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationChannel
        fields = ['id', 'name', 'channel_type', 'config', 'status',
                  'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class NotificationRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationRecord
        fields = ['id', 'channel', 'channel_type', 'recipient', 'subject',
                  'content', 'status', 'error', 'sent_at', 'created_at']
        read_only_fields = fields
