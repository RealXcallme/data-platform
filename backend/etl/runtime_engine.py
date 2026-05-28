"""ETL Runtime Engine — 拓扑排序（执行逻辑已迁移至 runtime_executor.py）"""
from collections import deque


def topological_sort(nodes, edges):
    """Kahn's Algorithm — 返回拓扑排序后的节点列表，无法排序时返回部分结果"""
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
