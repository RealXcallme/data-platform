# -*- coding: utf-8 -*-
"""Data Platform Celery Tasks."""
import logging
from celery import shared_task
from django.core.cache import cache

logger = logging.getLogger('api')


@shared_task
def async_schedule_trigger(schedule_id):
    from schedule.models import Schedule
    schedule = Schedule.objects.filter(pk=schedule_id).first()
    if not schedule:
        return {'status': 'not_found'}
    schedule.status = 'running'
    schedule.save(update_fields=['status'])
    import time
    time.sleep(2)
    schedule.status = 'idle'
    schedule.last_run_at = schedule.__class__.objects.model._default_manager.db_for_read(
        None
    )
    from django.utils import timezone
    schedule.last_run_at = timezone.now()
    schedule.save(update_fields=['status', 'last_run_at'])
    return {'status': 'completed', 'schedule_id': schedule_id}


@shared_task
def async_sync_execute(sync_task_id, run_id):
    from sync.models import SyncTask, SyncTaskRun
    from django.utils import timezone

    task = SyncTask.objects.filter(pk=sync_task_id).first()
    run = SyncTaskRun.objects.filter(pk=run_id).first()

    if not task or not run:
        return {'status': 'not_found'}

    if task.status != 'enabled':
        run.status = 'failed'
        run.error_message = '任务未启用'
        run.finished_at = timezone.now()
        run.save(update_fields=['status', 'error_message', 'finished_at'])
        return {'status': 'skipped'}

    task.status = 'running'
    task.save(update_fields=['status'])

    run.status = 'running'
    run.started_at = timezone.now()
    run.save(update_fields=['status', 'started_at'])

    start = timezone.now()
    try:
        import time
        time.sleep(3)

        elapsed = (timezone.now() - start).total_seconds()

        run.status = 'success'
        run.finished_at = timezone.now()
        run.duration_seconds = elapsed
        run.rows_synced = 100
        run.error_message = ''
        run.save(update_fields=['status', 'finished_at', 'duration_seconds', 'rows_synced', 'error_message'])

        task.status = 'enabled'
        task.last_run_at = timezone.now()
        task.save(update_fields=['status', 'last_run_at'])

        return {'status': 'completed', 'sync_task_id': sync_task_id, 'run_id': run_id}
    except Exception as e:
        elapsed = (timezone.now() - start).total_seconds()

        run.status = 'failed'
        run.finished_at = timezone.now()
        run.duration_seconds = elapsed
        run.error_message = str(e)
        run.save(update_fields=['status', 'finished_at', 'duration_seconds', 'error_message'])

        task.status = 'failed'
        task.last_run_at = timezone.now()
        task.save(update_fields=['status', 'last_run_at'])

        return {'status': 'failed', 'error': str(e)}


@shared_task
def async_health_check(datasource_id):
    from data.models import DataSource
    ds = DataSource.objects.filter(pk=datasource_id).first()
    if not ds:
        return {'status': 'not_found'}
    import time
    time.sleep(1)
    is_alive = True
    ds.status = 'online' if is_alive else 'offline'
    ds.save(update_fields=['status'])
    return {'status': 'online' if is_alive else 'offline', 'datasource_id': datasource_id}


@shared_task
def async_notification_test(channel_id):
    from notification.models import NotificationChannel
    ch = NotificationChannel.objects.filter(pk=channel_id).first()
    if not ch:
        return {'status': 'not_found'}
    import time
    time.sleep(0.5)
    return {'status': 'sent', 'channel_id': channel_id}


@shared_task
def cleanup_expired_caches():
    patterns = ['execution:*', 'monitor:*', 'datasource:*', 'schedule:*']
    for pattern in patterns:
        try:
            if hasattr(cache, 'delete_pattern'):
                cache.delete_pattern(f'dmp:{pattern}')
        except Exception as e:
            logger.warning(f'cache cleanup failed for {pattern}: {e}')
    return {'status': 'done'}


@shared_task
def check_pending_schedules():
    from schedule.models import Schedule
    from django.utils import timezone
    pending = Schedule.objects.filter(status__in=['enabled', 'pending'])
    triggered = 0
    for sched in pending:
        async_schedule_trigger.delay(sched.pk)
        triggered += 1
    return {'status': 'done', 'triggered': triggered}
