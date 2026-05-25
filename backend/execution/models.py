from django.db import models


class ExecutionTask(models.Model):
    STATUS_CHOICES = (
        ('pending', '等待中'),
        ('running', '运行中'),
        ('success', '成功'),
        ('failed', '失败'),
    )

    name = models.CharField(max_length=100)
    source_type = models.CharField(max_length=50, default='database')
    cron_expression = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    current_step = models.CharField(max_length=100, default='created')
    priority_level = models.CharField(max_length=20, default='medium')
    record_offset = models.IntegerField(default=0)
    created_by = models.CharField(max_length=100, default='admin')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name
