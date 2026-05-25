from django.db import models


class Announcement(models.Model):
    PRIORITY_CHOICES = (
        ('critical', '紧急'),
        ('standard', '普通'),
    )

    title = models.CharField(max_length=48)
    content = models.TextField()
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='standard')
    status = models.CharField(max_length=20, default='active')
    created_by = models.CharField(max_length=100, default='system-admin')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
