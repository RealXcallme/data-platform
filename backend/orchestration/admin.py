from django.contrib import admin
from .models import Workflow, WorkflowNode, WorkflowEdge


class WorkflowNodeInline(admin.TabularInline):
    model = WorkflowNode
    extra = 1


class WorkflowEdgeInline(admin.TabularInline):
    model = WorkflowEdge
    extra = 1


@admin.register(Workflow)
class WorkflowAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status', 'created_by', 'created_at')
    search_fields = ('name', 'description')
    list_filter = ('status', 'created_at')
    inlines = [WorkflowNodeInline, WorkflowEdgeInline]
