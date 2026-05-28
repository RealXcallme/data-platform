from django.db import models


class SyncTask(models.Model):
    """数据同步任务配置"""
    name = models.CharField(max_length=128, verbose_name='任务名称')
    datasource = models.ForeignKey(
        'data.DataSource', on_delete=models.CASCADE, related_name='sync_tasks',
        verbose_name='数据源'
    )
    mode = models.CharField(
        max_length=16,
        choices=[('full', '全量同步'), ('incremental', '增量同步')],
        verbose_name='同步模式'
    )
    target_table = models.CharField(max_length=128, verbose_name='目标表')
    primary_key = models.CharField(max_length=64, blank=True, default='id', verbose_name='主键字段')
    incremental_field = models.CharField(max_length=64, blank=True, default='', verbose_name='增量字段')
    frequency = models.CharField(
        max_length=32, default='manual',
        choices=[
            ('manual', '手动'),
            ('hourly', '每小时'),
            ('daily', '每天'),
            ('weekly', '每周'),
            ('cron', 'Cron 表达式'),
        ],
        verbose_name='执行频次'
    )
    cron_expression = models.CharField(max_length=64, blank=True, default='', verbose_name='Cron 表达式')
    status = models.CharField(
        max_length=16, default='paused',
        choices=[
            ('enabled', '已启用'),
            ('paused', '已暂停'),
            ('running', '运行中'),
            ('failed', '失败'),
        ],
        verbose_name='状态'
    )
    last_run_at = models.DateTimeField(null=True, blank=True, verbose_name='最近执行时间')
    next_run_at = models.DateTimeField(null=True, blank=True, verbose_name='下次执行时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'sync_tasks'
        ordering = ['-created_at']
        verbose_name = '同步任务'
        verbose_name_plural = '同步任务'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'datasource_id': self.datasource_id,
            'datasource_name': self.datasource.name,
            'mode': self.mode,
            'target_table': self.target_table,
            'primary_key': self.primary_key,
            'incremental_field': self.incremental_field,
            'frequency': self.frequency,
            'cron_expression': self.cron_expression,
            'status': self.status,
            'last_run_at': self.last_run_at.isoformat() if self.last_run_at else None,
            'next_run_at': self.next_run_at.isoformat() if self.next_run_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }


class SyncTaskRun(models.Model):
    """同步任务执行记录"""
    task = models.ForeignKey(SyncTask, on_delete=models.CASCADE, related_name='runs', verbose_name='所属任务')
    status = models.CharField(
        max_length=16, default='running',
        choices=[
            ('running', '运行中'),
            ('success', '成功'),
            ('failed', '失败'),
        ],
        verbose_name='执行状态'
    )
    started_at = models.DateTimeField(auto_now_add=True, verbose_name='开始时间')
    finished_at = models.DateTimeField(null=True, blank=True, verbose_name='结束时间')
    duration_seconds = models.FloatField(null=True, blank=True, verbose_name='耗时(秒)')
    rows_synced = models.IntegerField(default=0, verbose_name='同步行数')
    error_message = models.TextField(blank=True, default='', verbose_name='错误信息')

    class Meta:
        db_table = 'sync_task_runs'
        ordering = ['-started_at']
        verbose_name = '执行记录'
        verbose_name_plural = '执行记录'
