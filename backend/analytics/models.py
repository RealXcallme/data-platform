from django.db import models
from django.contrib.auth.models import User


class Dashboard(models.Model):
    """分析看板"""
    name = models.CharField(max_length=128, verbose_name='看板名称')
    description = models.TextField(blank=True, default='', verbose_name='描述')
    layout_json = models.JSONField(default=dict, verbose_name='布局配置')
    status = models.CharField(
        max_length=16, default='draft',
        choices=[('draft', '草稿'), ('active', '已发布'), ('archived', '已归档')],
        verbose_name='状态'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'dashboards'
        ordering = ['-updated_at']
        verbose_name = '分析看板'
        verbose_name_plural = '分析看板'

    def to_dict(self, include_widgets=False):
        data = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'layout_json': self.layout_json,
            'status': self.status,
            'widget_count': self.widgets.count(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_widgets:
            data['widgets'] = [w.to_dict() for w in self.widgets.all()]
        return data


class ChartWidget(models.Model):
    """图表组件"""
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name='widgets', verbose_name='所属看板')
    title = models.CharField(max_length=128, verbose_name='图表标题')
    chart_type = models.CharField(
        max_length=16,
        choices=[('line', '折线图'), ('bar', '柱状图'), ('pie', '饼图')],
        verbose_name='图表类型'
    )
    data_source_type = models.CharField(max_length=32, default='mock', verbose_name='数据源类型')
    config_json = models.JSONField(default=dict, verbose_name='图表配置')
    position = models.IntegerField(default=0, verbose_name='排序')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'chart_widgets'
        ordering = ['position']
        verbose_name = '图表组件'
        verbose_name_plural = '图表组件'

    def to_dict(self):
        return {
            'id': self.id,
            'dashboard_id': self.dashboard_id,
            'title': self.title,
            'chart_type': self.chart_type,
            'data_source_type': self.data_source_type,
            'config_json': self.config_json,
            'position': self.position,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class DashboardVersion(models.Model):
    """看板版本快照 — 支持回滚与差异对比。"""
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE,
                                  related_name='versions')
    version_no = models.PositiveIntegerField()
    note = models.CharField(max_length=200, blank=True, default='')
    snapshot = models.JSONField(default=dict,
                                help_text='完整快照：layout_json + 全部 widget')
    created_by = models.ForeignKey(User, null=True, blank=True,
                                   on_delete=models.SET_NULL,
                                   related_name='dashboard_versions')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dashboard_versions'
        ordering = ['-version_no']
        unique_together = ('dashboard', 'version_no')

    def to_dict(self, include_snapshot=False):
        data = {
            'id': self.id, 'dashboard_id': self.dashboard_id,
            'version_no': self.version_no, 'note': self.note,
            'created_by': self.created_by.username if self.created_by else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_snapshot:
            data['snapshot'] = self.snapshot
        return data


class DashboardExport(models.Model):
    """导出记录（V1.0：仅记录 CSV/JSON 导出，PNG/PDF 标注 unsupported）。"""
    STATUS_CHOICES = (
        ('completed', 'completed'),
        ('unsupported', 'unsupported'),
        ('failed', 'failed'),
    )
    FORMAT_CHOICES = (
        ('csv', 'CSV'),
        ('json', 'JSON'),
        ('png', 'PNG'),
        ('pdf', 'PDF'),
    )
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name='exports')
    format = models.CharField(max_length=8, choices=FORMAT_CHOICES)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES)
    payload_size = models.IntegerField(default=0)
    payload = models.TextField(blank=True, default='',
                               help_text='CSV/JSON 文本（V1.0 直接落库，方便后续下载）')
    message = models.CharField(max_length=300, blank=True, default='')
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='dashboard_exports')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dashboard_exports'
        ordering = ['-created_at']

    def to_dict(self, include_payload=False):
        data = {
            'id': self.id, 'dashboard_id': self.dashboard_id,
            'format': self.format, 'status': self.status,
            'payload_size': self.payload_size, 'message': self.message,
            'created_by': self.created_by.username if self.created_by else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_payload:
            data['payload'] = self.payload
        return data


class DashboardShare(models.Model):
    """限时分享链接（V1.0：token + 可选密码 + 过期时间）。"""
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name='shares')
    token = models.CharField(max_length=64, unique=True)
    password = models.CharField(max_length=64, blank=True, default='')
    expires_at = models.DateTimeField(null=True, blank=True)
    ip_whitelist = models.CharField(max_length=500, blank=True, default='',
                                    help_text='逗号分隔的 IP 白名单')
    revoked = models.BooleanField(default=False)
    access_count = models.IntegerField(default=0)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                                   related_name='dashboard_shares')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dashboard_shares'
        ordering = ['-created_at']

    def to_dict(self):
        return {
            'id': self.id, 'dashboard_id': self.dashboard_id,
            'token': self.token, 'has_password': bool(self.password),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'ip_whitelist': self.ip_whitelist,
            'revoked': self.revoked, 'access_count': self.access_count,
            'created_by': self.created_by.username if self.created_by else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
