"""Runtime Dispatcher —— 调度层，将"调度"与"执行"解耦"""


def dispatch(run_id):
    """
    当前阶段：同步调用 executor
    后续接 Celery：
        from celery import current_app
        current_app.send_task('etl.tasks.execute_run', args=[run_id])
    """
    from .runtime_executor import execute_run
    execute_run(run_id)
