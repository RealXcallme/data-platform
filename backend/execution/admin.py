from django.contrib import admin
from .models import ExecutionTask


@admin.register(ExecutionTask)
class ExecutionTaskAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'source_type',
        'status',
        'priority_level',
        'current_step',
        'created_at',
    )
    search_fields = ('name', 'source_type')
    list_filter = ('status', 'priority_level', 'source_type')
