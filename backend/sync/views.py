"""SyncTask CRUD + enable/disable/execute/history API Views"""
from datetime import datetime, timezone

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Q

from .models import SyncTask, SyncTaskRun
from data.models import DataSource
from common.response import success, fail, get_json_body
from permissions.decorators import has_permission


# ==================== List + Create ====================

@method_decorator(csrf_exempt, name='dispatch')
class SyncTaskListView(View):
    """GET 列表 + POST 新建"""

    def get(self, request):
        """GET /api/v1/sync-tasks/"""
        try:
            page = int(request.GET.get('page', 1))
            page_size = int(request.GET.get('page_size', 20))
            search = request.GET.get('search', '').strip()
            mode = request.GET.get('mode', '').strip()
            status = request.GET.get('status', '').strip()
            datasource_id = request.GET.get('datasource_id', '').strip()

            qs = SyncTask.objects.select_related('datasource').all()

            if search:
                qs = qs.filter(Q(name__icontains=search) | Q(target_table__icontains=search))
            if mode:
                qs = qs.filter(mode=mode)
            if status:
                qs = qs.filter(status=status)
            if datasource_id:
                qs = qs.filter(datasource_id=int(datasource_id))

            total = qs.count()
            offset = (page - 1) * page_size
            items = [t.to_dict() for t in qs[offset:offset + page_size]]

            return success({'items': items, 'total': total, 'page': page, 'page_size': page_size})
        except Exception as e:
            return fail(f'Failed to list sync tasks: {str(e)}', 500)

    def post(self, request):
        """POST /api/v1/sync-tasks/"""
        try:
            data = get_json_body(request)

            name = (data.get('name') or '').strip()
            datasource_id = data.get('datasource_id')
            mode = (data.get('mode') or '').strip()
            target_table = (data.get('target_table') or '').strip()
            frequency = data.get('frequency', 'manual')
            cron_expression = (data.get('cron_expression') or '').strip()
            incremental_field = (data.get('incremental_field') or '').strip()

            # --- 校验 ---
            errors = []
            if not name:
                errors.append({'field': 'name', 'message': '任务名称不能为空'})
            if not datasource_id:
                errors.append({'field': 'datasource_id', 'message': '请选择数据源'})
            if mode not in ('full', 'incremental'):
                errors.append({'field': 'mode', 'message': '无效的同步模式'})
            if not target_table:
                errors.append({'field': 'target_table', 'message': '目标表名不能为空'})
            if mode == 'incremental' and not incremental_field:
                errors.append({'field': 'incremental_field', 'message': '增量模式下增量字段必填'})
            if frequency not in ('manual', 'hourly', 'daily', 'weekly', 'cron'):
                errors.append({'field': 'frequency', 'message': '无效的频次'})
            if frequency == 'cron' and not cron_expression:
                errors.append({'field': 'cron_expression', 'message': 'Cron 频次下表达式必填'})

            if errors:
                return fail('参数校验失败', 400, errors)

            # 校验数据源存在
            try:
                ds = DataSource.objects.get(id=datasource_id)
            except DataSource.DoesNotExist:
                return fail('所选数据源不存在', 400, [{'field': 'datasource_id', 'message': '数据源不存在'}])

            task = SyncTask.objects.create(
                name=name,
                datasource=ds,
                mode=mode,
                target_table=target_table,
                primary_key=data.get('primary_key', 'id'),
                incremental_field=incremental_field,
                frequency=frequency,
                cron_expression=cron_expression,
                status='paused',
            )

            return success(task.to_dict(), '创建成功', 201)
        except Exception as e:
            return fail(f'创建失败: {str(e)}', 500)


# ==================== Detail + Update + Delete ====================

@method_decorator(csrf_exempt, name='dispatch')
class SyncTaskDetailView(View):
    """GET 详情 + PUT 编辑 + DELETE 删除"""

    def get(self, request, task_id):
        """GET /api/v1/sync-tasks/{id}/"""
        try:
            task = SyncTask.objects.select_related('datasource').get(id=task_id)
            return success(task.to_dict())
        except SyncTask.DoesNotExist:
            return fail('同步任务不存在', 404)
        except Exception as e:
            return fail(f'查询失败: {str(e)}', 500)

    def put(self, request, task_id):
        """PUT /api/v1/sync-tasks/{id}/"""
        try:
            task = SyncTask.objects.get(id=task_id)
            data = get_json_body(request)

            # 基本字段
            str_fields = ['name', 'mode', 'target_table', 'primary_key',
                          'incremental_field', 'frequency', 'cron_expression']
            for f in str_fields:
                if f in data and data[f] is not None:
                    setattr(task, f, data[f])

            # 特殊处理：切换数据源
            if 'datasource_id' in data and data['datasource_id'] is not None:
                try:
                    task.datasource = DataSource.objects.get(id=data['datasource_id'])
                except DataSource.DoesNotExist:
                    return fail('所选数据源不存在', 400, [{'field': 'datasource_id', 'message': '数据源不存在'}])

            # 编辑时校验
            errors = []
            if task.mode == 'incremental' and not task.incremental_field:
                errors.append({'field': 'incremental_field', 'message': '增量模式下增量字段必填'})
            if task.frequency == 'cron' and not task.cron_expression:
                errors.append({'field': 'cron_expression', 'message': 'Cron 频次下表达式必填'})

            if errors:
                return fail('参数校验失败', 400, errors)

            task.save()
            task.refresh_from_db()
            return success(task.to_dict(), '更新成功')
        except SyncTask.DoesNotExist:
            return fail('同步任务不存在', 404)
        except Exception as e:
            return fail(f'更新失败: {str(e)}', 500)

    def delete(self, request, task_id):
        """DELETE /api/v1/sync-tasks/{id}/"""
        try:
            task = SyncTask.objects.get(id=task_id)
            task.delete()
            return success(None, '删除成功')
        except SyncTask.DoesNotExist:
            return fail('同步任务不存在', 404)
        except Exception as e:
            return fail(f'删除失败: {str(e)}', 500)


# ==================== Enable / Disable ====================

@method_decorator(csrf_exempt, name='dispatch')
class SyncTaskEnableView(View):
    def post(self, request, task_id):
        try:
            task = SyncTask.objects.get(id=task_id)
            task.status = 'enabled'
            task.save()
            return success(task.to_dict(), '已启用')
        except SyncTask.DoesNotExist:
            return fail('同步任务不存在', 404)


@method_decorator(csrf_exempt, name='dispatch')
class SyncTaskDisableView(View):
    def post(self, request, task_id):
        try:
            task = SyncTask.objects.get(id=task_id)
            task.status = 'paused'
            task.save()
            return success(task.to_dict(), '已暂停')
        except SyncTask.DoesNotExist:
            return fail('同步任务不存在', 404)


# ==================== Execute (桩) ====================

@method_decorator(csrf_exempt, name='dispatch')
class SyncTaskExecuteView(View):
    """手动执行（桩实现：直接创建一条 success 记录）"""

    def post(self, request, task_id):
        if not has_permission(request, 'sync:execute'):
            return fail('权限不足，需要 sync:execute', 403)
        try:
            task = SyncTask.objects.select_related('datasource').get(id=task_id)

            import random
            now = datetime.now(timezone.utc)
            duration = round(random.uniform(1.5, 15.0), 2)
            rows = random.randint(100, 50000)

            run = SyncTaskRun.objects.create(
                task=task,
                status='success',
                started_at=now,
                finished_at=now,
                duration_seconds=duration,
                rows_synced=rows,
            )

            # 更新任务状态 & 执行时间
            task.status = 'enabled'
            task.last_run_at = now
            task.save()

            return success({
                'execution_id': run.id,
                'task_id': task.id,
                'task_name': task.name,
                'status': run.status,
                'duration_seconds': run.duration_seconds,
                'rows_synced': run.rows_synced,
                'started_at': run.started_at.isoformat(),
            }, '执行完成')
        except SyncTask.DoesNotExist:
            return fail('同步任务不存在', 404)
        except Exception as e:
            return fail(f'执行失败: {str(e)}', 500)


# ==================== History ====================

@method_decorator(csrf_exempt, name='dispatch')
class SyncTaskHistoryView(View):
    """执行历史（最近 20 条）"""

    def get(self, request, task_id):
        try:
            task = SyncTask.objects.get(id=task_id)
            runs = SyncTaskRun.objects.filter(task=task).order_by('-started_at')[:20]

            items = [{
                'id': r.id,
                'status': r.status,
                'started_at': r.started_at.isoformat() if r.started_at else None,
                'finished_at': r.finished_at.isoformat() if r.finished_at else None,
                'duration_seconds': r.duration_seconds,
                'rows_synced': r.rows_synced,
                'error_message': r.error_message,
            } for r in runs]

            return success({'items': items, 'total': len(items)})
        except SyncTask.DoesNotExist:
            return fail('同步任务不存在', 404)
        except Exception as e:
            return fail(f'查询失败: {str(e)}', 500)
