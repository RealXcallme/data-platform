"""审计日志服务 — 统一 log_action() 入口"""
from .models import AuditLog


def log_action(**kwargs):
    """创建一条审计日志。接受 model 定义的字段为参数"""
    defaults = {
        'module': kwargs.get('module', ''),
        'action': kwargs.get('action', ''),
        'resource_type': kwargs.get('resource_type', ''),
        'resource_id': kwargs.get('resource_id', ''),
        'resource_name': kwargs.get('resource_name', ''),
        'operator': kwargs.get('operator', 'anonymous'),
        'role': kwargs.get('role', ''),
        'method': kwargs.get('method', ''),
        'path': kwargs.get('path', ''),
        'ip': kwargs.get('ip', ''),
        'status': kwargs.get('status', 'success'),
        'error_message': kwargs.get('error_message', ''),
    }
    return AuditLog.objects.create(**defaults)
