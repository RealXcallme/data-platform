from django.db import models
from django.contrib.auth.models import User


class TaskSchedule(models.Model):
    STATUS_CHOICES = (
        ('enabled', 'enabled'),
        ('disabled', 'disabled'),
    )
    TASK_TYPE_CHOICES = (
        ('etl_flow', 'ETL Flow'),
        ('sync_task', 'Sync Task'),
        ('shell', 'Shell Command'),
        ('http', 'HTTP Callback'),
        ('custom', 'Custom'),
    )

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, default='')
    cron_expression = models.CharField(max_length=100)
    task_type = models.CharField(max_length=32, choices=TASK_TYPE_CHOICES, default='custom')
    target_ref = models.CharField(max_length=200, blank=True, default='')
    payload = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='enabled')
    last_run_at = models.DateTimeField(null=True, blank=True)
    next_run_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='schedules')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class TaskExecutionLog(models.Model):
    STATUS_CHOICES = (
        ('queued', 'queued'),
        ('running', 'running'),
        ('success', 'success'),
        ('failed', 'failed'),
    )
    TRIGGER_CHOICES = (
        ('cron', 'cron'),
        ('manual', 'manual'),
        ('retry', 'retry'),
    )

    schedule = models.ForeignKey(TaskSchedule, on_delete=models.CASCADE, related_name='executions')
    trigger = models.CharField(max_length=16, choices=TRIGGER_CHOICES, default='manual')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='queued')
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    duration_ms = models.IntegerField(null=True, blank=True)
    output = models.TextField(blank=True, default='')
    error = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['-started_at']
