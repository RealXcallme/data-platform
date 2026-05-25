"""Runtime Executor —— 执行层，纯执行逻辑"""
import copy
import random
from datetime import datetime, timezone
from collections import deque

from .models import ETLFlowRun, ETLNodeRun


def topological_sort(nodes, edges):
    """Kahn's Algorithm"""
    if not nodes:
        return []
    adj = {n['id']: [] for n in nodes}
    in_degree = {n['id']: 0 for n in nodes}
    node_map = {n['id']: n for n in nodes}
    for e in edges:
        src, tgt = e.get('source', ''), e.get('target', '')
        if src in adj and tgt in adj:
            adj[src].append(tgt)
            in_degree[tgt] += 1
    queue = deque([nid for nid, deg in in_degree.items() if deg == 0])
    result = []
    while queue:
        nid = queue.popleft()
        result.append(node_map[nid])
        for neighbor in adj.get(nid, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    return result


def execute_run(run_id):
    """执行一次 ETL 流程"""
    run = ETLFlowRun.objects.get(id=run_id)

    canvas = run.snapshot_json or {}
    nodes = copy.deepcopy(canvas.get('nodes', []))
    edges = canvas.get('edges', [])

    # 空画布
    if not nodes:
        run.status = 'failed'
        run.error_message = '画布上没有节点'
        run.finished_at = datetime.now(timezone.utc)
        run.duration_seconds = 0
        run.save()
        return

    # 拓扑排序
    ordered = topological_sort(nodes, edges)
    if len(ordered) != len(nodes):
        run.status = 'failed'
        run.error_message = '画布存在环路，无法执行'
        run.finished_at = datetime.now(timezone.utc)
        run.duration_seconds = 0
        run.save()
        return

    # 标记开始
    run.status = 'running'
    run.started_at = datetime.now(timezone.utc)
    run.total_nodes = len(nodes)
    run.save()

    node_map = {n['id']: n for n in nodes}
    run_map = {}
    now = datetime.now(timezone.utc)

    success_count = 0
    failed_count = 0
    skipped_count = 0

    for idx, node in enumerate(ordered):
        nid = node['id']
        ndata = node.get('data', {})
        ntype = node.get('type', '')
        nlabel = ndata.get('label', ntype)

        # 更新当前节点
        run.current_node_id = nid
        run.save(update_fields=['current_node_id'])

        node_start = datetime.now(timezone.utc)

        # 检查前驱
        should_skip = False
        for e in edges:
            if e.get('target') == nid:
                pred_run = run_map.get(e.get('source'))
                if pred_run and pred_run.status in ('failed', 'skipped'):
                    should_skip = True
                    break

        if should_skip:
            node_run = ETLNodeRun.objects.create(
                flow_run=run, node_id=nid, node_type=ntype, node_label=nlabel,
                status='skipped', execution_order=idx,
                input_rows=0, output_rows=0,
                error_message='前置节点执行失败', node_data=ndata,
                started_at=node_start, finished_at=node_start, duration_seconds=0,
            )
            run_map[nid] = node_run
            skipped_count += 1

        elif ndata.get('force_fail'):
            node_end = datetime.now(timezone.utc)
            node_run = ETLNodeRun.objects.create(
                flow_run=run, node_id=nid, node_type=ntype, node_label=nlabel,
                status='failed', execution_order=idx,
                input_rows=0, output_rows=0,
                error_message='Force fail triggered', node_data=ndata,
                started_at=node_start, finished_at=node_end,
                duration_seconds=(node_end - node_start).total_seconds(),
            )
            run_map[nid] = node_run
            failed_count += 1

        else:
            input_rows = 0
            for e in edges:
                if e.get('target') == nid:
                    pred_run = run_map.get(e.get('source'))
                    if pred_run:
                        input_rows += pred_run.output_rows
            if ntype == 'source':
                output_rows = random.randint(1000, 100000)
            else:
                output_rows = max(0, input_rows + random.randint(-500, 500))

            node_end = datetime.now(timezone.utc)
            node_run = ETLNodeRun.objects.create(
                flow_run=run, node_id=nid, node_type=ntype, node_label=nlabel,
                status='success', execution_order=idx,
                input_rows=input_rows, output_rows=output_rows,
                error_message='', node_data=ndata,
                started_at=node_start, finished_at=node_end,
                duration_seconds=(node_end - node_start).total_seconds(),
            )
            run_map[nid] = node_run
            success_count += 1

    # 聚合
    total_duration = (datetime.now(timezone.utc) - now).total_seconds()
    run.status = 'failed' if failed_count > 0 else 'success'
    run.success_nodes = success_count
    run.failed_nodes = failed_count
    run.skipped_nodes = skipped_count
    run.duration_seconds = round(total_duration, 3)
    run.finished_at = datetime.now(timezone.utc)
    run.current_node_id = ''
    run.save()
