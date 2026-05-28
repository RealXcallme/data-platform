# -*- coding: utf-8 -*-
"""Access Control Serializers."""
from rest_framework import serializers
from .models import DepartmentIsolationPolicy, ResourceAccessRule


class DepartmentIsolationPolicySerializer(serializers.ModelSerializer):
    department = serializers.CharField(help_text='部门名称')
    project = serializers.CharField(help_text='项目名称')
    data_domain = serializers.CharField(help_text='数据域')
    isolation_level = serializers.ChoiceField(
        choices=[('strict', '严格'), ('normal', '中等'), ('loose', '宽松')],
        help_text='隔离级别：strict=严格, normal=中等, loose=宽松',
    )
    owner = serializers.CharField(help_text='负责人')
    status = serializers.ChoiceField(
        choices=[('enabled', '已启用'), ('disabled', '已停用'), ('expired', '已过期')],
        help_text='状态：enabled=已启用, disabled=已停用, expired=已过期',
    )
    effective_at = serializers.DateTimeField(required=False, allow_null=True, help_text='生效时间')
    expired_at = serializers.DateTimeField(required=False, allow_null=True, help_text='过期时间')
    description = serializers.CharField(required=False, allow_blank=True, help_text='说明')

    class Meta:
        model = DepartmentIsolationPolicy
        fields = [
            'id', 'department', 'project', 'data_domain', 'isolation_level',
            'owner', 'status', 'effective_at', 'expired_at', 'description',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ResourceAccessRuleSerializer(serializers.ModelSerializer):
    resource_name = serializers.CharField(help_text='资源名称')
    resource_type = serializers.ChoiceField(
        choices=[
            ('table', '数据表'), ('column', '字段'), ('report', '报表'),
            ('task', '任务'), ('dashboard', '看板'), ('dataset', '数据集'), ('api', 'API'),
        ],
        help_text='资源类型',
    )
    subject_type = serializers.ChoiceField(
        choices=[('user', '用户'), ('role', '角色'), ('department', '部门')],
        help_text='授权对象类型',
    )
    subject_name = serializers.CharField(help_text='授权对象名称')
    permission_scope = serializers.JSONField(
        required=False, default=list,
        help_text='权限范围数组，如 ["read", "write"]',
    )
    conditions = serializers.JSONField(required=False, default=dict, help_text='条件 JSON')
    status = serializers.ChoiceField(
        choices=[('active', '已生效'), ('inactive', '未生效'), ('expired', '已过期')],
        help_text='状态',
    )
    expired_at = serializers.DateTimeField(required=False, allow_null=True, help_text='过期时间')
    description = serializers.CharField(required=False, allow_blank=True, help_text='说明')

    class Meta:
        model = ResourceAccessRule
        fields = [
            'id', 'resource_name', 'resource_type', 'subject_type',
            'subject_name', 'permission_scope', 'conditions', 'status',
            'expired_at', 'description', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
