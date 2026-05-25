// Execution Monitor mock handlers
import { syncTasks, syncRuns, delay, ok, fail, dsName } from '../store'

export function matchExecution(method, url) {
  // GET /executions/
  if (method === 'GET' && url === '/executions/') {
    return async (config) => {
      const params = config.params || {}
      const search = (params.search || '').toLowerCase()
      const status = params.status || ''
      const taskId = params.task_id || ''
      const startDate = params.start_date || ''
      const endDate = params.end_date || ''
      const page = parseInt(params.page) || 1
      const pageSize = parseInt(params.page_size) || 20

      let filtered = [...syncRuns]
      if (search) {
        filtered = filtered.filter(r => {
          const task = syncTasks.find(t => t.id === r.task_id)
          const name = task ? dsName(task.datasource_id) : ''
          return (task?.name || '').toLowerCase().includes(search) || name.toLowerCase().includes(search)
        })
      }
      if (status)  filtered = filtered.filter(r => r.status === status)
      if (taskId)  filtered = filtered.filter(r => r.task_id === parseInt(taskId))
      if (startDate) filtered = filtered.filter(r => r.started_at?.startsWith(startDate))
      if (endDate)   filtered = filtered.filter(r => r.started_at && r.started_at <= endDate + 'T23:59:59Z')

      const total = filtered.length
      const start = (page - 1) * pageSize
      const items = filtered.slice(start, start + pageSize).map(runToDict)

      await delay(150)
      return [200, ok({ items, total, page, page_size: pageSize })]
    }
  }

  // GET /executions/stats/
  if (method === 'GET' && url === '/executions/stats/') {
    return async () => {
      const today = new Date().toISOString().slice(0, 10)
      const todayRuns = syncRuns.filter(r => r.started_at?.startsWith(today))
      const todayTotal = todayRuns.length
      const todaySuccess = todayRuns.filter(r => r.status === 'success').length
      const todayFailed = todayRuns.filter(r => r.status === 'failed').length
      const successRate = todayTotal > 0 ? +((todaySuccess / todayTotal) * 100).toFixed(1) : 0
      const durations = todayRuns.map(r => r.duration_seconds).filter(Boolean)
      const avgDuration = durations.length > 0 ? +(durations.reduce((a, b) => a + b, 0) / durations.length).toFixed(1) : 0
      const totalRows = todayRuns.reduce((s, r) => s + (r.rows_synced || 0), 0)

      const recentSuccess = syncRuns.filter(r => r.status === 'success').slice(0, 5).map(runToDict)
      const recentFailures = syncRuns.filter(r => r.status === 'failed').slice(0, 5).map(runToDict)

      await delay(100)
      return [200, ok({
        today_total: todayTotal, today_success: todaySuccess, today_failed: todayFailed,
        success_rate: successRate, avg_duration_seconds: avgDuration, total_rows_synced: totalRows,
        recent_runs: recentSuccess, recent_failures: recentFailures,
      })]
    }
  }

  // GET /executions/trends/?days=7
  if (method === 'GET' && url === '/executions/trends/') {
    return async (config) => {
      const days = parseInt(config?.params?.days) || 7
      const items = []
      const now = new Date()
      for (let i = days - 1; i >= 0; i--) {
        const d = new Date(now)
        d.setDate(d.getDate() - i)
        const ds = d.toISOString().slice(0, 10)
        const dayRuns = syncRuns.filter(r => r.started_at?.startsWith(ds))
        items.push({
          date: ds,
          total: dayRuns.length,
          success: dayRuns.filter(r => r.status === 'success').length,
          failed: dayRuns.filter(r => r.status === 'failed').length,
        })
      }
      await delay(100)
      return [200, ok({ items, days })]
    }
  }

  return null
}

function runToDict(r) {
  const task = syncTasks.find(t => t.id === r.task_id)
  return {
    id: r.id, task_id: r.task_id,
    task_name: task?.name || '-',
    datasource_name: task ? dsName(task.datasource_id) : '-',
    status: r.status, trigger_type: 'manual',
    started_at: r.started_at, finished_at: r.finished_at,
    duration_seconds: r.duration_seconds, rows_synced: r.rows_synced,
    error_message: r.error_message,
  }
}
