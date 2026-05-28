from django.db import models


class ETLFlow(models.Model):
    """ETL 流程配置"""
    name = models.CharField(max_length=128, verbose_name='流程名称')
    description = models.TextField(blank=True, default='', verbose_name='描述')
    canvas_json = models.JSONField(default=dict, verbose_name='画布数据')
    status = models.CharField(
        max_length=16, default='draft',
        choices=[
            ('draft', '草稿'),
            ('active', '已发布'),
            ('archived', '已归档'),
        ],
        verbose_name='状态'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'etl_flows'
        ordering = ['-updated_at']
        verbose_name = 'ETL 流程'
        verbose_name_plural = 'ETL 流程'

    def to_dict(self, include_canvas=True):
        data = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_canvas:
            data['canvas_json'] = self.canvas_json or {'nodes': [], 'edges': []}
        return data


class ETLFlowRun(models.Model):
    """一次 ETL 流程执行"""
    flow = models.ForeignKey(ETLFlow, on_delete=models.CASCADE, related_name='runs', verbose_name='所属流程')
    snapshot_json = models.JSONField(verbose_name='画布快照')
    status = models.CharField(
        max_length=16, default='pending',
        choices=[
            ('pending', '等待中'),
            ('running', '运行中'),
            ('success', '成功'),
            ('failed', '失败'),
            ('cancelled', '已取消'),
        ],
        verbose_name='状态'
    )
    total_nodes = models.IntegerField(default=0, verbose_name='总节点数')
    success_nodes = models.IntegerField(default=0, verbose_name='成功节点数')
    failed_nodes = models.IntegerField(default=0, verbose_name='失败节点数')
    skipped_nodes = models.IntegerField(default=0, verbose_name='跳过节点数')
    error_message = models.TextField(blank=True, default='', verbose_name='错误信息')
    trigger_mode = models.CharField(max_length=16, default='manual', choices=[('manual','手动'),('schedule','定时'),('api','API')], verbose_name='触发方式')
    current_node_id = models.CharField(max_length=64, blank=True, default='', verbose_name='当前节点ID')
    started_at = models.DateTimeField(null=True, blank=True, verbose_name='开始时间')
    finished_at = models.DateTimeField(null=True, blank=True, verbose_name='结束时间')
    duration_seconds = models.FloatField(null=True, blank=True, verbose_name='耗时(秒)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'etl_flow_runs'
        ordering = ['-created_at']
        verbose_name = '流程执行记录'
        verbose_name_plural = '流程执行记录'

    def to_dict(self, include_nodes=False):
        data = {
            'id': self.id,
            'flow_id': self.flow_id,
            'flow_name': self.flow.name,
            'status': self.status,
            'trigger_mode': self.trigger_mode,
            'current_node_id': self.current_node_id,
            'total_nodes': self.total_nodes,
            'success_nodes': self.success_nodes,
            'failed_nodes': self.failed_nodes,
            'skipped_nodes': self.skipped_nodes,
            'error_message': self.error_message,
            'duration_seconds': self.duration_seconds,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'finished_at': self.finished_at.isoformat() if self.finished_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_nodes:
            data['snapshot_json'] = self.snapshot_json
            data['node_runs'] = [nr.to_dict() for nr in self.node_runs.all()]
        return data


class ETLNodeRun(models.Model):
    """流程中单个节点的执行记录"""
    flow_run = models.ForeignKey(ETLFlowRun, on_delete=models.CASCADE, related_name='node_runs', verbose_name='所属执行')
    node_id = models.CharField(max_length=64, verbose_name='节点ID')
    node_type = models.CharField(max_length=16, verbose_name='节点类型')
    node_label = models.CharField(max_length=128, verbose_name='节点名称')
    status = models.CharField(
        max_length=16, default='pending',
        choices=[
            ('pending', '等待中'),
            ('running', '运行中'),
            ('success', '成功'),
            ('failed', '失败'),
            ('skipped', '已跳过'),
        ],
        verbose_name='状态'
    )
    execution_order = models.IntegerField(default=0, verbose_name='执行顺序')
    input_rows = models.IntegerField(default=0, verbose_name='输入行数')
    output_rows = models.IntegerField(default=0, verbose_name='输出行数')
    error_message = models.TextField(blank=True, default='', verbose_name='错误信息')
    node_data = models.JSONField(default=dict, verbose_name='节点数据快照')
    started_at = models.DateTimeField(null=True, blank=True, verbose_name='开始时间')
    finished_at = models.DateTimeField(null=True, blank=True, verbose_name='结束时间')
    duration_seconds = models.FloatField(null=True, blank=True, verbose_name='耗时(秒)')

    class Meta:
        db_table = 'etl_node_runs'
        ordering = ['execution_order']
        verbose_name = '节点执行记录'
        verbose_name_plural = '节点执行记录'

    def to_dict(self):
        return {
            'id': self.id,
            'node_id': self.node_id,
            'node_type': self.node_type,
            'node_label': self.node_label,
            'status': self.status,
            'execution_order': self.execution_order,
            'input_rows': self.input_rows,
            'output_rows': self.output_rows,
            'error_message': self.error_message,
            'duration_seconds': self.duration_seconds,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'finished_at': self.finished_at.isoformat() if self.finished_at else None,
        }
