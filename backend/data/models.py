import base64
import hashlib

from django.conf import settings
from django.db import models
from django.contrib.auth.models import User


def _get_fernet():
    from cryptography.fernet import Fernet
    key = base64.urlsafe_b64encode(hashlib.sha256(settings.SECRET_KEY.encode()).digest())
    return Fernet(key)


def _encrypt_password(raw):
    if not raw:
        return ''
    try:
        return _get_fernet().encrypt(raw.encode()).decode()
    except Exception:
        return raw


def _decrypt_password(encrypted):
    if not encrypted:
        return ''
    try:
        return _get_fernet().decrypt(encrypted.encode()).decode()
    except Exception:
        return encrypted


class DataSource(models.Model):
    name = models.CharField(max_length=128, verbose_name='数据源名称')
    type = models.CharField(max_length=32, verbose_name='类型')
    host = models.CharField(max_length=256, verbose_name='主机地址')
    port = models.IntegerField(verbose_name='端口')
    database = models.CharField(max_length=128, blank=True, default='', verbose_name='数据库名')
    username = models.CharField(max_length=128, blank=True, default='', verbose_name='用户名')
    password = models.CharField(max_length=512, blank=True, default='', verbose_name='密码')
    status = models.CharField(
        max_length=16, default='unknown',
        choices=[
            ('healthy', '健康'),
            ('abnormal', '异常'),
            ('unknown', '未知'),
        ],
        verbose_name='状态'
    )
    enabled = models.BooleanField(default=True, verbose_name='启用')
    description = models.TextField(blank=True, default='', verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'datasources'
        ordering = ['-created_at']
        verbose_name = '数据源'
        verbose_name_plural = '数据源'

    def save(self, *args, **kwargs):
        if self.password and not self.password.startswith('gAAAAA'):
            self.password = _encrypt_password(self.password)
        super().save(*args, **kwargs)

    def get_password(self):
        return _decrypt_password(self.password)

    def to_dict(self, include_password=False):
        data = {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'host': self.host,
            'port': self.port,
            'database': self.database,
            'username': self.username,
            'status': self.status,
            'enabled': self.enabled,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        return data


class CleanTemplate(models.Model):
    CATEGORY_CHOICES = (
        ('finance', '金融交易'),
        ('behavior', '行为日志'),
        ('iot', 'IoT 数据'),
        ('general', '通用'),
    )
    name = models.CharField(max_length=128, unique=True)
    category = models.CharField(max_length=32, choices=CATEGORY_CHOICES, default='general')
    description = models.TextField(blank=True, default='')
    rules = models.JSONField(default=list, blank=True,
                             help_text='规则数组：[{type:"deduplicate","key":"id"}, ...]')
    required_fields = models.JSONField(default=list, blank=True,
                                       help_text='应用本模板要求的字段列表')
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='clean_templates')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'clean_templates'
        ordering = ['-created_at']

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'category': self.category,
            'description': self.description, 'rules': self.rules,
            'required_fields': self.required_fields,
            'created_by': self.created_by.username if self.created_by else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
