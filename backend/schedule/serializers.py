from rest_framework import serializers
from .models import TaskSchedule, TaskExecutionLog


class TaskExecutionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskExecutionLog
        fields = ['id', 'schedule', 'trigger', 'status', 'started_at',
                  'finished_at', 'duration_ms', 'output', 'error']
        read_only_fields = fields


class TaskScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskSchedule
        fields = ['id', 'name', 'description', 'cron_expression', 'task_type',
                  'target_ref', 'payload', 'status', 'last_run_at', 'next_run_at',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'last_run_at', 'next_run_at', 'created_at', 'updated_at']
