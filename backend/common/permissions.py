# -*- coding: utf-8 -*-
"""Data Platform — Role-Based Access Control Permissions."""

from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_superuser)


class IsOperator(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        return bool(request.user.role in ('admin', 'operator'))


class IsDataEngineer(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        return bool(request.user.role in ('admin', 'operator', 'data_engineer'))


class IsAuditor(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        return bool(request.user.role in ('admin', 'auditor'))


class ReadOnly(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.method in ('GET', 'HEAD', 'OPTIONS')


class ResourceAccessPermission(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        return self._check_resource_access(request)

    def _check_resource_access(self, request):
        try:
            from access_control.models import ResourceAccessRule
            rules = ResourceAccessRule.objects.filter(
                subject_name=request.user.username,
                subject_type='user',
                status='active',
            )
            if not rules.exists():
                rules = ResourceAccessRule.objects.filter(
                    subject_name=request.user.role,
                    subject_type='role',
                    status='active',
                )
            required_scope = self._get_required_scope(request.method)
            for rule in rules:
                scopes = rule.permission_scope or []
                if required_scope in scopes or 'manage' in scopes:
                    return True
            return False
        except Exception:
            return request.user.is_staff

    def _get_required_scope(self, method):
        mapping = {
            'GET': 'read', 'HEAD': 'read', 'OPTIONS': 'read',
            'POST': 'write', 'PUT': 'write', 'PATCH': 'write',
            'DELETE': 'manage',
        }
        return mapping.get(method, 'read')
