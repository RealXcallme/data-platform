// SyncTask mock handlers
import {
  syncTasks, syncRuns, nextStId, nextRunId,
  delay, ok, fail, stToDict,
} from '../store'

export function matchSync(method, url) {
  // GET /sync-tasks/
  if (method === 'GET' && url === '/sync-tasks/') {
    return async (config) => {
      const params = config.params || {}
      const search = (params.search || '').toLowerCase()
      const mode = params.mode || ''
      const status = params.status || ''
      const page = parseInt(params.page) || 1
      const pageSize = parseInt(params.page_size) || 20

      let filtered = [...syncTasks]
      if (search) filtered = filtered.filter(t => t.name.toLowerCase().includes(search) || t.target_table.toLowerCase().includes(search))
      if (mode)   filtered = filtered.filter(t => t.mode === mode)
      if (status) filtered = filtered.filter(t => t.status === status)

      const total = filtered.length
      const start = (page - 1) * pageSize
      const items = filtered.slice(start, start + pageSize).map(stToDict)

      await delay(150)
      return [200, ok({ items, total, page, page_size: pageSize })]
    }
  }

  // POST /sync-tasks/
  if (method === 'POST' && url === '/sync-tasks/') {
    return async (config) => {
      const body = JSON.parse(config.data || '{}')
      if (!body.name || !body.datasource_id || !body.mode || !body.target_table) {
        return [400, fail(400, '必填字段不完整', [{ message: '请填写所有必填字段' }])]
      }
      if (body.mode === 'incremental' && !body.incremental_field) {
        return [400, fail(400, '增量模式下增量字段必填', [{ field: 'incremental_field', message: '必填' }])]
      }
      if (body.frequency === 'cron' && !body.cron_expression) {
        return [400, fail(400, 'Cron 频次下表达式必填', [{ field: 'cron_expression', message: '必填' }])]
      }
      const t = {
        id: nextStId++, name: body.name, datasource_id: body.datasource_id,
        mode: body.mode, target_table: body.target_table,
        primary_key: body.primary_key || 'id',
        incremental_field: body.incremental_field || '',
        frequency: body.frequency || 'manual',
        cron_expression: body.cron_expression || '',
        status: 'paused', last_run_at: null, next_run_at: null,
        created_at: new Date().toISOString(), updated_at: new Date().toISOString()
      }
      syncTasks.unshift(t)
      await delay(150)
      return [201, ok(stToDict(t), '创建成功')]
    }
  }

  // GET /sync-tasks/:id
  const stDetail = url.match(/^\/sync-tasks\/(\d+)\/$/)
  if (method === 'GET' && stDetail) {
    const id = parseInt(stDetail[1])
    const t = syncTasks.find(x => x.id === id)
    if (!t) return async () => [404, fail(404, '同步任务不存在')]
    return async () => { await delay(100); return [200, ok(stToDict(t))] }
  }

  // PUT /sync-tasks/:id/
  const stPut = url.match(/^\/sync-tasks\/(\d+)\/$/)
  if (method === 'PUT' && stPut) {
    return async (config) => {
      const id = parseInt(stPut[1])
      const t = syncTasks.find(x => x.id === id)
      if (!t) return [404, fail(404, '同步任务不存在')]
      const body = JSON.parse(config.data || '{}')
      const fields = ['name', 'datasource_id', 'mode', 'target_table', 'primary_key', 'incremental_field', 'frequency', 'cron_expression']
      fields.forEach(f => { if (body[f] !== undefined && body[f] !== null) t[f] = body[f] })
      t.updated_at = new Date().toISOString()
      await delay(150)
      return [200, ok(stToDict(t), '更新成功')]
    }
  }

  // DELETE /sync-tasks/:id/
  const stDel = url.match(/^\/sync-tasks\/(\d+)\/$/)
  if (method === 'DELETE' && stDel) {
    return async () => {
      const id = parseInt(stDel[1])
      const idx = syncTasks.findIndex(t => t.id === id)
      if (idx === -1) return [404, fail(404, '同步任务不存在')]
      syncTasks.splice(idx, 1)
      for (let i = syncRuns.length - 1; i >= 0; i--) {
        if (syncRuns[i].task_id === id) syncRuns.splice(i, 1)
      }
      await delay(100)
      return [200, ok(null, '删除成功')]
    }
  }

  // POST /sync-tasks/:id/enable/
  const stEnable = url.match(/^\/sync-tasks\/(\d+)\/enable\/$/)
  if (method === 'POST' && stEnable) {
    return async () => {
      const id = parseInt(stEnable[1])
      const t = syncTasks.find(x => x.id === id)
      if (!t) return [404, fail(404, '同步任务不存在')]
      t.status = 'enabled'
      t.updated_at = new Date().toISOString()
      await delay(100)
      return [200, ok(stToDict(t), '已启用')]
    }
  }

  // POST /sync-tasks/:id/disable/
  const stDisable = url.match(/^\/sync-tasks\/(\d+)\/disable\/$/)
  if (method === 'POST' && stDisable) {
    return async () => {
      const id = parseInt(stDisable[1])
      const t = syncTasks.find(x => x.id === id)
      if (!t) return [404, fail(404, '同步任务不存在')]
      t.status = 'paused'
      t.updated_at = new Date().toISOString()
      await delay(100)
      return [200, ok(stToDict(t), '已暂停')]
    }
  }

  // POST /sync-tasks/:id/execute/
  const stExecute = url.match(/^\/sync-tasks\/(\d+)\/execute\/$/)
  if (method === 'POST' && stExecute) {
    return async () => {
      const id = parseInt(stExecute[1])
      const t = syncTasks.find(x => x.id === id)
      if (!t) return [404, fail(404, '同步任务不存在')]
      await delay(500)
      const duration = +(Math.random() * 20 + 1).toFixed(2)
      const rows = Math.floor(Math.random() * 50000) + 100
      const now = new Date().toISOString()
      syncRuns.unshift({
        id: nextRunId++, task_id: id,
        status: 'success', started_at: now, finished_at: now,
        duration_seconds: duration, rows_synced: rows, error_message: ''
      })
      t.status = 'enabled'
      t.last_run_at = now
      t.updated_at = now
      return [200, ok({
        execution_id: nextRunId - 1, task_id: id, task_name: t.name,
        status: 'success', duration_seconds: duration,
        rows_synced: rows, started_at: now
      }, '执行完成')]
    }
  }

  // GET /sync-tasks/:id/history/
  const stHistory = url.match(/^\/sync-tasks\/(\d+)\/history\/$/)
  if (method === 'GET' && stHistory) {
    return async () => {
      const id = parseInt(stHistory[1])
      const items = syncRuns.filter(r => r.task_id === id).slice(0, 20).map(r => ({
        id: r.id, status: r.status,
        started_at: r.started_at, finished_at: r.finished_at,
        duration_seconds: r.duration_seconds,
        rows_synced: r.rows_synced, error_message: r.error_message,
      }))
      await delay(100)
      return [200, ok({ items, total: items.length })]
    }
  }

  return null
}
