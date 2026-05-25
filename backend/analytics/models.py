from django.db import models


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
