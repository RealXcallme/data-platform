from django.db import models


class Workflow(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, default='draft')
    created_by = models.CharField(max_length=100, default='admin')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class WorkflowNode(models.Model):
    workflow = models.ForeignKey(Workflow, related_name='nodes', on_delete=models.CASCADE)
    node_key = models.CharField(max_length=100)
    name = models.CharField(max_length=100)
    node_type = models.CharField(max_length=50, default='task')
    config = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.name


class WorkflowEdge(models.Model):
    workflow = models.ForeignKey(Workflow, related_name='edges', on_delete=models.CASCADE)
    source = models.CharField(max_length=100)
    target = models.CharField(max_length=100)

    def __str__(self):
        return f'{self.source} -> {self.target}'
