from django.db import models


class AuditLog(models.Model):
    module = models.CharField(max_length=32, verbose_name='模块')
    action = models.CharField(max_length=16, verbose_name='操作')
    resource_type = models.CharField(max_length=64, blank=True, default='', verbose_name='资源类型')
    resource_id = models.CharField(max_length=64, blank=True, default='', verbose_name='资源ID')
    resource_name = models.CharField(max_length=256, blank=True, default='', verbose_name='资源名称')
    operator = models.CharField(max_length=64, default='anonymous', verbose_name='操作者')
    role = models.CharField(max_length=16, blank=True, default='', verbose_name='角色')
    method = models.CharField(max_length=8, blank=True, default='', verbose_name='方法')
    path = models.CharField(max_length=512, blank=True, default='', verbose_name='路径')
    ip = models.CharField(max_length=64, blank=True, default='', verbose_name='IP')
    status = models.CharField(max_length=8, default='success', verbose_name='状态')
    error_message = models.TextField(blank=True, default='', verbose_name='错误信息')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='时间')

    class Meta:
        db_table = 'audit_logs'
        ordering = ['-created_at']
        verbose_name = '审计日志'
        verbose_name_plural = '审计日志'

    def to_dict(self):
        return {
            'id': self.id,
            'module': self.module,
            'action': self.action,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'resource_name': self.resource_name,
            'operator': self.operator,
            'role': self.role,
            'method': self.method,
            'path': self.path,
            'ip': self.ip,
            'status': self.status,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
