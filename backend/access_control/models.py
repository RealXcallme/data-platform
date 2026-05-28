# -*- coding: utf-8 -*-
"""Access Control Models — Department Isolation Policies + Resource Access Rules."""
from django.db import models


ISOLATION_LEVEL_CHOICES = (
    ('strict', '严格'),
    ('normal', '中等'),
    ('loose', '宽松'),
)

ISOLATION_STATUS_CHOICES = (
    ('enabled', '已启用'),
    ('disabled', '已停用'),
    ('expired', '已过期'),
)

RESOURCE_TYPE_CHOICES = (
    ('table', '数据表'),
    ('column', '字段'),
    ('report', '报表'),
    ('task', '任务'),
    ('dashboard', '看板'),
    ('dataset', '数据集'),
    ('api', 'API'),
)

SUBJECT_TYPE_CHOICES = (
    ('user', '用户'),
    ('role', '角色'),
    ('department', '部门'),
)

ACCESS_STATUS_CHOICES = (
    ('active', '已生效'),
    ('inactive', '未生效'),
    ('expired', '已过期'),
)


class DepartmentIsolationPolicy(models.Model):
    department = models.CharField(max_length=200)
    project = models.CharField(max_length=200)
    data_domain = models.CharField(max_length=200)
    isolation_level = models.CharField(
        max_length=16, choices=ISOLATION_LEVEL_CHOICES, default='normal'
    )
    owner = models.CharField(max_length=100)
    status = models.CharField(
        max_length=16, choices=ISOLATION_STATUS_CHOICES, default='enabled'
    )
    effective_at = models.DateTimeField(null=True, blank=True)
    expired_at = models.DateTimeField(null=True, blank=True)
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.department} — {self.project}'


class ResourceAccessRule(models.Model):
    resource_name = models.CharField(max_length=200)
    resource_type = models.CharField(
        max_length=32, choices=RESOURCE_TYPE_CHOICES, default='table'
    )
    subject_type = models.CharField(
        max_length=32, choices=SUBJECT_TYPE_CHOICES, default='user'
    )
    subject_name = models.CharField(max_length=200)
    permission_scope = models.JSONField(default=list, blank=True)
    conditions = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=16, choices=ACCESS_STATUS_CHOICES, default='active'
    )
    expired_at = models.DateTimeField(null=True, blank=True)
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.resource_name} → {self.subject_name}'
