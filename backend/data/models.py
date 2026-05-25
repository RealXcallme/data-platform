from django.db import models


class DataSource(models.Model):
    """数据源连接配置"""
    name = models.CharField(max_length=128, verbose_name='数据源名称')
    type = models.CharField(max_length=32, verbose_name='类型')
    host = models.CharField(max_length=256, verbose_name='主机地址')
    port = models.IntegerField(verbose_name='端口')
    database = models.CharField(max_length=128, blank=True, default='', verbose_name='数据库名')
    username = models.CharField(max_length=128, blank=True, default='', verbose_name='用户名')
    password = models.CharField(max_length=256, blank=True, default='', verbose_name='密码')
    status = models.CharField(
        max_length=16, default='unknown',
        choices=[
            ('healthy', '健康'),
            ('abnormal', '异常'),
            ('unknown', '未知'),
        ],
        verbose_name='状态'
    )
    description = models.TextField(blank=True, default='', verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'datasources'
        ordering = ['-created_at']
        verbose_name = '数据源'
        verbose_name_plural = '数据源'

    def to_dict(self, include_password=False):
        """序列化为字典，默认不包含密码"""
        data = {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'host': self.host,
            'port': self.port,
            'database': self.database,
            'username': self.username,
            'status': self.status,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_password:
            data['password'] = self.password
        return data
