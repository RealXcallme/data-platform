from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Announcement(models.Model):
    PRIORITY_CHOICES = (
        ('critical', '紧急'),
        ('high', '高'),
        ('standard', '普通'),
        ('low', '低'),
    )
    STATUS_CHOICES = (
        ('active', '已发布'),
        ('archived', '已归档'),
    )

    title = models.CharField(max_length=200, verbose_name='标题')
    content = models.TextField(verbose_name='内容')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='standard', verbose_name='优先级')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name='状态')
    target_departments = models.JSONField(null=True, blank=True, verbose_name='目标部门')
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name='过期时间')
    archived_at = models.DateTimeField(null=True, blank=True, verbose_name='归档时间')

    class Meta:
        db_table = 'announcements'
        app_label = 'announcements'
        ordering = ['-created_at']
        verbose_name = '公告'
        verbose_name_plural = '公告'

    def __str__(self):
        return self.title

    @property
    def is_expired(self):
        if self.expires_at is None:
            return False
        return self.expires_at < timezone.now()

    @property
    def is_archived(self):
        return self.status == 'archived'


class AnnouncementRead(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, verbose_name='公告')
    read_at = models.DateTimeField(default=timezone.now, verbose_name='阅读时间')

    class Meta:
        db_table = 'announcement_reads'
        app_label = 'announcements'
        unique_together = ('user', 'announcement')
        ordering = ['-read_at']
        verbose_name = '公告阅读记录'
        verbose_name_plural = '公告阅读记录'

    def __str__(self):
        return f'{self.user.username} read {self.announcement.title}'


class AnnouncementReceipt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, verbose_name='公告')
    confirmed_at = models.DateTimeField(default=timezone.now, verbose_name='确认时间')
    notes = models.TextField(blank=True, default='', verbose_name='备注')

    class Meta:
        db_table = 'announcement_receipts'
        app_label = 'announcements'
        unique_together = ('user', 'announcement')
        ordering = ['-confirmed_at']
        verbose_name = '公告回执'
        verbose_name_plural = '公告回执'

    def __str__(self):
        return f'{self.user.username} confirmed {self.announcement.title}'


def get_user_department_codes(user):
    if not user or not user.is_authenticated:
        return []
    if user.is_superuser:
        return None
    codes = list(user.groups.values_list('name', flat=True))
    return codes if codes else []
