from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'module', 'action', 'operator', 'resource_name', 'status', 'created_at')
    search_fields = ('operator', 'resource_name', 'path')
    list_filter = ('module', 'action', 'status', 'created_at')
