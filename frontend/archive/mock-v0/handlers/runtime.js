// Runtime mock handlers
import { etlFlowSeeds } from '../data'
import { syncTasks, delay, ok, fail } from '../store'

// Runtime mock state
let runIdCounter = 1
const runs = []  // { id, flow_id, flow_name, status, snapshot_json, node_runs[], ... }

export function matchRuntime(method, url) {
  // POST /etl-flows/:id/run/
  const runMatch = url.match(/^\/etl-flows\/(\d+)\/run\/$/)
  if (method === 'POST' && runMatch) {
    return async () => {
      const flowId = parseInt(runMatch[1])
      const flow = etlFlowSeeds.find(f => f.id === flowId)
      if (!flow) return [404, fail(404, '流程不存在')]

      const canvas = flow.canvas_json || {}
      const nodes = canvas.nodes || []
      const edges = canvas.edges || []

      if (!nodes.length) return [400, fail(400, '画布上没有节点')]

      const nodeRuns = []
      let hasFailed = false
      let successCount = 0, failedCount = 0, skippedCount = 0

      // Simple topological: nodes already in order (linear flow)
      nodes.forEach((n, idx) => {
        let status = 'success'
        let errMsg = ''
        let inputRows = 0
        let outputRows = Math.floor(Math.random() * 50000) + 100
        const duration = +(Math.random() * 0.3 + 0.01).toFixed(3)

        if (hasFailed) {
          status = 'skipped'
          outputRows = 0
          errMsg = '前置节点执行失败'
          skippedCount++
        } else if (n.data?.force_fail) {
          status = 'failed'
          outputRows = 0
          errMsg = 'Force fail triggered'
          hasFailed = true
          failedCount++
        } else {
          if (idx > 0) inputRows = nodeRuns[idx - 1].output_rows
          successCount++
        }

        nodeRuns.push({
          id: runIdCounter * 100 + idx + 1,
          node_id: n.id,
          node_type: n.type,
          node_label: n.data?.label || n.type,
          status,
          execution_order: idx,
          input_rows: inputRows,
          output_rows: outputRows,
          error_message: errMsg,
          node_data: n.data || {},
          duration_seconds: status === 'skipped' ? 0 : duration,
          started_at: new Date().toISOString(),
          finished_at: new Date().toISOString(),
        })
      })

      const run = {
        id: runIdCounter++,
        flow_id: flowId,
        flow_name: flow.name,
        status: hasFailed ? 'failed' : 'success',
        snapshot_json: { nodes, edges },
        total_nodes: nodes.length,
        success_nodes: successCount,
        failed_nodes: failedCount,
        skipped_nodes: skippedCount,
        error_message: hasFailed ? '存在失败节点' : '',
        duration_seconds: nodeRuns.reduce((s, n) => s + (n.duration_seconds || 0), 0),
        started_at: new Date().toISOString(),
        finished_at: new Date().toISOString(),
        created_at: new Date().toISOString(),
        node_runs: nodeRuns,
      }
      runs.unshift(run)

      await delay(400)
      return [200, ok(run, '执行完成')]
    }
  }

  // GET /etl-runs/:id/
  const detailMatch = url.match(/^\/etl-runs\/(\d+)\/$/)
  if (method === 'GET' && detailMatch) {
    const id = parseInt(detailMatch[1])
    const run = runs.find(r => r.id === id)
    if (!run) return async () => [404, fail(404, '运行记录不存在')]
    return async () => { await delay(100); return [200, ok({ ...run })] }
  }

  // GET /etl-runs/:id/graph/
  const graphMatch = url.match(/^\/etl-runs\/(\d+)\/graph\/$/)
  if (method === 'GET' && graphMatch) {
    const id = parseInt(graphMatch[1])
    const run = runs.find(r => r.id === id)
    if (!run) return async () => [404, fail(404, '运行记录不存在')]

    const canvas = run.snapshot_json || {}
    const nodes = (canvas.nodes || []).map(n => ({
      ...n,
      run_status: run.node_runs?.find(nr => nr.node_id === n.id)?.status || 'pending',
    }))

    return async () => {
      await delay(100)
      return [200, ok({ run_id: run.id, status: run.status, nodes, edges: canvas.edges || [] })]
    }
  }

  return null
}
