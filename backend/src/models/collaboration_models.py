from django.db import models
from django.contrib.auth.models import User
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone
import logging
import os
import json
from croniter import croniter
logger = logging.getLogger(__name__)
class SharedResource(models.Model):
    RESOURCE_TYPES = [
        ('DB_POSTGRESQL', 'PostgreSQL Database'),
        ('DB_MONGODB', 'MongoDB Collection'),
        ('API_REST', 'RESTful API'),
        ('API_GRPC', 'gRPC Service'),
        ('FILE_CSV', 'CSV File'),
        ('FILE_PARQUET', 'Parquet Dataset'),
        ('KAFKA_TOPIC', 'Kafka Stream'),
        ('S3_BUCKET', 'S3 Object Storage'),
    ]
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES, default='FILE_CSV')
    storage_path = models.CharField(max_length=512, help_text="Full path or URI for resource access")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shared_resources')
    project = models.ForeignKey('Project', on_delete=models.CASCADE, related_name='resources')
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_sync_time = models.DateTimeField(null=True, blank=True)
    sync_status = models.CharField(
        max_length=15,
        choices=[
            ('PENDING', 'Pending Sync'),
            ('PROCESSING', 'In Progress'),
            ('SUCCESS', 'Complete'),
            ('FAILED', 'Error'),
            ('PARTIAL', 'Partial Success')
        ],
        default='PENDING'
    )
    sync_interval = models.IntegerField(default=86400, help_text="Seconds between sync cycles")
    storage_size = models.BigIntegerField(default=0)
    checksum = models.CharField(max_length=64, blank=True, null=True)
    def calculate_storage_size(self):
        """Calculate physical storage size for local files or cloud objects"""
        if self.resource_type not in ['FILE_CSV', 'FILE_PARQUET']:
            return 0
        try:
            if os.path.exists(self.storage_path):
                size = os.path.getsize(self.storage_path)
                if size != self.storage_size:
                    self.storage_size = size
                    self.save(update_fields=['storage_size'])
                return size
            else:
                logger.warning(f"File {self.storage_path} not found")
                return 0
        except Exception as e:
            logger.error(f"Size calculation failed for {self.storage_path}: {str(e)}")
            self.sync_status = 'FAILED'
            self.save(update_fields=['sync_status'])
            return 0
    def generate_checksum(self):
        """Generate SHA-256 checksum for file integrity verification"""
        import hashlib
        if self.resource_type not in ['FILE_CSV', 'FILE_PARQUET']:
            return None
        try:
            hasher = hashlib.sha256()
            with open(self.storage_path, 'rb') as f:
                while chunk := f.read(8192):
                    hasher.update(chunk)
            self.checksum = hasher.hexdigest()
            self.save(update_fields=['checksum'])
            return self.checksum
        except Exception as e:
            logger.error(f"Checksum generation failed: {str(e)}")
            return None
    def __str__(self):
        return f"{self.get_resource_type_display()}:{self.storage_path[:40]}..."
class Comment(models.Model):
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_comments')
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    parent_comment = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='child_comments')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_edited = models.BooleanField(default=False)
    edit_count = models.IntegerField(default=0)
    def is_reply(self):
        """Determine if comment is nested under another comment"""
        return self.parent_comment is not None
    def get_mentioned_users(self):
        """Extract @mentioned users from comment content"""
        import re
        mentions = []
        pattern = r'@(\w+)'
        matches = re.findall(pattern, self.content)
        for username in matches:
            try:
                user = User.objects.get(username=username)
                mentions.append(user)
            except User.DoesNotExist:
                continue
        return mentions
    def __str__(self):
        return f"Comment by {self.author.username} at {self.created_at.strftime('%Y-%m-%d %H:%M')}"
class Task(models.Model):
    TASK_PRIORITIES = [(i, f"Priority {i}") for i in range(1, 11)]
    STATUS_CHOICES = [
        ('QUEUED', 'Waiting Execution'),
        ('RUNNING', 'In Progress'),
        ('COMPLETED', 'Success'),
        ('FAILED', 'Error'),
        ('PAUSED', 'Manual Pause'),
        ('TIMED_OUT', 'Exceeded Timeout'),
        ('RETRYING', 'Retry Attempt'),
        ('CANCELLED', 'User Cancelled')
    ]
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    cron_schedule = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='QUEUED')
    priority = models.IntegerField(choices=TASK_PRIORITIES, default=5)
    parameters = models.JSONField(default=dict)
    timeout_seconds = models.IntegerField(default=3600)
    max_retries = models.IntegerField(default=3)
    retry_delay = models.IntegerField(default=300)
    last_run_duration = models.FloatField(default=0.0)
    error_log = models.TextField(blank=True, null=True)
    celery_task_id = models.UUIDField(null=True, blank=True)
    dependencies = models.ManyToManyField('self', symmetrical=False, related_name='dependent_tasks', blank=True)
    def save(self, *args, **kwargs):
        """Custom save logic for task state management"""
        if self.error_log and self.error_count >= self.max_retries:
            self.status = 'FAILED'
        super().save(*args, **kwargs)
    def schedule_next_run(self):
        """Calculate next execution time using cron expression"""
        if not self.cron_schedule:
            return False
        try:
            now = timezone.now()
            iter = croniter(self.cron_schedule, now)
            next_run = iter.get_next(datetime)
            self.next_run_time = next_run
            self.save(update_fields=['next_run_time'])
            return True
        except Exception as e:
            logger.error(f"Cron scheduling failed for {self.name}: {str(e)}")
            return False
    def check_dependencies(self):
        """Verify all dependency tasks are completed successfully"""
        for dep in self.dependencies.all():
            if dep.status != 'COMPLETED':
                return False
        return True
    def execute(self):
        """Simulate task execution logic with error handling"""
        if not self.check_dependencies():
            self.status = 'QUEUED'
            self.save()
            return False
        start_time = timezone.now()
        try:
            # Simulated task execution with random failure probability
            import random
            if random.random() < 0.15:  # 15% failure chance
                raise RuntimeError("Simulated task failure")
            # Actual processing logic here
            self.last_run_duration = (timezone.now() - start_time).total_seconds()
            self.status = 'COMPLETED'
            self.save()
            return True
        except Exception as e:
            self.error_log = str(e)[:1024]
            self.error_count += 1
            if self.error_count <= self.max_retries:
                self.status = 'RETRYING'
            else:
                self.status = 'FAILED'
            self.save()
            return False
    def __str__(self):
        return f"Task[{self.status}]: {self.name}"
class Version(models.Model):
    resource = models.ForeignKey(SharedResource, on_delete=models.CASCADE, related_name='resource_versions')
    version_number = models.IntegerField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='version_creations')
    created_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    previous_version = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='next_versions')
    data_diff = models.JSONField(default=dict)
    metadata_snapshot = models.JSONField(default=dict)
    validation_results = models.JSONField(default=dict)
    def compare_versions(self):
        """Generate detailed difference report between current and previous version"""
        if not self.previous_version:
            return {"status": "Initial version"}
        diff = {
            "schema_changes": [],
            "data_changes": [],
            "metadata_changes": []
        }
        # Compare schema definitions
        current_schema = self.metadata_snapshot.get('schema', {})
        prev_schema = self.previous_version.metadata_snapshot.get('schema', {})
        for field in set(current_schema.keys()) | set(prev_schema.keys()):
            if current_schema.get(field) != prev_schema.get(field):
                diff["schema_changes"].append({
                    "field": field,
                    "old": prev_schema.get(field),
                    "new": current_schema.get(field)
                })
        # Compare data statistics
        current_stats = self.metadata_snapshot.get('data_stats', {})
        prev_stats = self.previous_version.metadata_snapshot.get('data_stats', {})
        for stat in current_stats.keys() & prev_stats.keys():
            if abs(current_stats[stat] - prev_stats[stat]) > 0.01:
                diff["data_changes"].append({
                    "statistic": stat,
                    "old": prev_stats[stat],
                    "new": current_stats[stat]
                })
        return diff
    def apply_validation(self):
        """Run data validation rules against current version"""
        import pandas as pd
        from io import StringIO
        # Example validation rules
        rules = {
            "required_columns": ['timestamp', 'user_id'],
            "value_ranges": {
                'age': (0, 120),
                'transaction_amount': (0, float('inf'))
            },
            "regex_patterns": {
                'email': r'^[\w\.-]+@[\w\.-]+\.\w+$'
            }
        }
        results = {}
        try:
            # Load data snapshot into DataFrame
            data_str = self.metadata_snapshot.get('sample_data', '')
            df = pd.read_csv(StringIO(data_str))
            # Check required columns
            missing_cols = [col for col in rules['required_columns'] if col not in df.columns]
            results['required_columns'] = 'PASS' if not missing_cols else f'MISSING: {",".join(missing_cols)}'
            # Check value ranges
            for col, (min_val, max_val) in rules['value_ranges'].items():
                if col in df.columns:
                    invalid = df[~df[col].between(min_val, max_val)]
                    results[col] = 'PASS' if invalid.empty else f'INVALID: {len(invalid)} rows'
            # Check regex patterns
            for col, pattern in rules['regex_patterns'].items():
                if col in df.columns:
                    matches = df[col].str.match(pattern)
                    invalid = df[~matches]
                    results[col] = 'PASS' if invalid.empty else f'INVALID: {len(invalid)} rows'
        except Exception as e:
            results['validation_error'] = str(e)
        self.validation_results = results
        self.save(update_fields=['validation_results'])
        return results
    def __str__(self):
        return f"v{self.version_number} of {self.resource.name}"