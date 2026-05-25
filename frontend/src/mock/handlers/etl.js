// ETL Flow mock handlers
import { etlFlowSeeds } from '../data'
import { delay, ok, fail } from '../store'

let nextId = Math.max(...etlFlowSeeds.map(f => f.id), 0) + 1
let flows = etlFlowSeeds.map(f => ({
  ...f,
  canvas_json: f.canvas_json ? JSON.parse(JSON.stringify(f.canvas_json)) : { nodes: [], edges: [] }
}))

function flowToListDict(f) {
  const { canvas_json, ...rest } = f
  return rest
}

export function matchETL(method, url) {
  // GET /etl-flows/
  if (method === 'GET' && url === '/etl-flows/') {
    return async (config) => {
      const params = config.params || {}
      const search = (params.search || '').toLowerCase()
      const status = params.status || ''
      const page = parseInt(params.page) || 1
      const pageSize = parseInt(params.page_size) || 20

      let filtered = [...flows]
      if (search) filtered = filtered.filter(f => f.name.toLowerCase().includes(search) || f.description.toLowerCase().includes(search))
      if (status) filtered = filtered.filter(f => f.status === status)

      const total = filtered.length
      const start = (page - 1) * pageSize
      const items = filtered.slice(start, start + pageSize).map(flowToListDict)

      await delay(150)
      return [200, ok({ items, total, page, page_size: pageSize })]
    }
  }

  // POST /etl-flows/
  if (method === 'POST' && url === '/etl-flows/') {
    return async (config) => {
      const body = JSON.parse(config.data || '{}')
      if (!body.name || !body.name.trim()) {
        return [400, fail(400, '流程名称不能为空', [{ field: 'name', message: '必填' }])]
      }
      const flow = {
        id: nextId++,
        name: body.name.trim(),
        description: body.description || '',
        status: 'draft',
        canvas_json: body.canvas_json || { nodes: [], edges: [] },
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      }
      flows.unshift(flow)
      await delay(150)
      return [201, ok(flow, '创建成功')]
    }
  }

  // GET /etl-flows/:id
  const detailMatch = url.match(/^\/etl-flows\/(\d+)\/$/)
  if (method === 'GET' && detailMatch) {
    const id = parseInt(detailMatch[1])
    const f = flows.find(x => x.id === id)
    if (!f) return async () => [404, fail(404, '流程不存在')]
    return async () => { await delay(100); return [200, ok({ ...f })] }
  }

  // PUT /etl-flows/:id/
  const putMatch = url.match(/^\/etl-flows\/(\d+)\/$/)
  if (method === 'PUT' && putMatch) {
    return async (config) => {
      const id = parseInt(putMatch[1])
      const f = flows.find(x => x.id === id)
      if (!f) return [404, fail(404, '流程不存在')]
      const body = JSON.parse(config.data || '{}')
      if (body.name !== undefined && body.name !== null) f.name = body.name
      if (body.description !== undefined) f.description = body.description
      if (body.canvas_json !== undefined && body.canvas_json !== null) f.canvas_json = body.canvas_json
      if (body.status !== undefined) f.status = body.status
      f.updated_at = new Date().toISOString()
      await delay(150)
      return [200, ok({ ...f }, '更新成功')]
    }
  }

  // DELETE /etl-flows/:id/
  const delMatch = url.match(/^\/etl-flows\/(\d+)\/$/)
  if (method === 'DELETE' && delMatch) {
    return async () => {
      const id = parseInt(delMatch[1])
      const idx = flows.findIndex(x => x.id === id)
      if (idx === -1) return [404, fail(404, '流程不存在')]
      flows.splice(idx, 1)
      await delay(100)
      return [200, ok(null, '删除成功')]
    }
  }

  // POST /etl-flows/:id/validate/
  const valMatch = url.match(/^\/etl-flows\/(\d+)\/validate\/$/)
  if (method === 'POST' && valMatch) {
    return async () => {
      const id = parseInt(valMatch[1])
      const f = flows.find(x => x.id === id)
      if (!f) return [404, fail(404, '流程不存在')]
      const canvas = f.canvas_json || {}
      const nodes = canvas.nodes || []
      const edges = canvas.edges || []
      const issues = []

      if (!nodes.length) {
        issues.push({ type: 'empty', message: '画布上没有节点' })
      } else {
        const nodeIds = nodes.map(n => n.id)
        if (new Set(nodeIds).size !== nodeIds.length) issues.push({ type: 'duplicate_id', message: '存在重复的节点 ID' })
        const idSet = new Set(nodeIds)
        const hasSource = nodes.some(n => n.type === 'source')
        const hasSink = nodes.some(n => n.type === 'sink')
        if (!hasSource || !hasSink) issues.push({ type: 'missing_required', message: '至少需要一个 Source 和 Sink 节点' })
        for (const e of edges) {
          if (!idSet.has(e.source)) issues.push({ type: 'invalid_edge', edge_id: e.id, message: `连线 source "${e.source}" 不存在` })
          if (!idSet.has(e.target)) issues.push({ type: 'invalid_edge', edge_id: e.id, message: `连线 target "${e.target}" 不存在` })
          if (e.source === e.target) issues.push({ type: 'self_loop', edge_id: e.id, message: '不允许节点连接自身' })
        }
      }

      await delay(200)
      return [200, ok({ valid: issues.length === 0, node_count: nodes.length, edge_count: edges.length, issues })]
    }
  }

  return null
}
