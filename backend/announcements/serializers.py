from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Announcement, AnnouncementRead, AnnouncementReceipt


class UserBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email')
        read_only_fields = fields


class AnnouncementSerializer(serializers.ModelSerializer):
    created_by = UserBriefSerializer(read_only=True)

    class Meta:
        model = Announcement
        fields = (
            'id', 'title', 'content', 'priority', 'status',
            'target_departments', 'created_by', 'created_at',
            'updated_at', 'expires_at', 'archived_at',
        )
        read_only_fields = ('id', 'created_by', 'created_at', 'updated_at')


class AnnouncementCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = (
            'title', 'content', 'priority', 'target_departments', 'expires_at',
        )

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class AnnouncementUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = (
            'title', 'content', 'priority', 'status',
            'target_departments', 'expires_at',
        )


class AnnouncementReadSerializer(serializers.ModelSerializer):
    user = UserBriefSerializer(read_only=True)

    class Meta:
        model = AnnouncementRead
        fields = ('id', 'user', 'announcement', 'read_at')
        read_only_fields = ('id', 'user', 'announcement', 'read_at')


class AnnouncementReceiptSerializer(serializers.ModelSerializer):
    user = UserBriefSerializer(read_only=True)

    class Meta:
        model = AnnouncementReceipt
        fields = ('id', 'user', 'announcement', 'confirmed_at', 'notes')
        read_only_fields = ('id', 'user', 'announcement', 'confirmed_at')


class AnnouncementStatsSerializer(serializers.Serializer):
    announcement_id = serializers.IntegerField()
    total_users = serializers.IntegerField()
    read_count = serializers.IntegerField()
    unread_count = serializers.IntegerField()
    receipt_count = serializers.IntegerField()
    read_users = UserBriefSerializer(many=True, read_only=True)
    receipt_users = serializers.ListField(child=serializers.DictField(), read_only=True)
