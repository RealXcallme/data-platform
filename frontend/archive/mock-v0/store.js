// Mock 共享状态 —— 可变数据数组 + 工具函数
// 所有 handler 文件从此 import，确保 CRUD 操作共享同一内存

import { users, dashboardStats, datasourceSeeds, syncTaskSeeds, syncRunSeeds } from './data'

// ==================== 可变数据 ====================
export let nextDsId = Math.max(...datasourceSeeds.map(d => d.id), 0) + 1
export let dataSources = datasourceSeeds.map(d => ({ ...d }))

export let nextStId = Math.max(...syncTaskSeeds.map(t => t.id), 0) + 1
export let nextRunId = Math.max(...syncRunSeeds.map(r => r.id), 0) + 1
export let syncTasks = syncTaskSeeds.map(t => ({ ...t }))
export let syncRuns = syncRunSeeds.map(r => ({ ...r }))

// Re-export 静态数据（只读）
export { users, dashboardStats, datasourceSeeds, syncTaskSeeds, syncRunSeeds }

// ==================== 工具函数 ====================
export function delay(ms = 200) {
  return new Promise(resolve => setTimeout(resolve, ms))
}

export function ok(data, message = 'success') {
  return { code: 200, message, data }
}

export function fail(code, message, errors = null) {
  return { code, message, errors }
}

export function parseBody(configData) {
  if (!configData) return {}
  if (typeof configData === 'object') return configData
  try { return JSON.parse(configData) } catch { return {} }
}

export function fakeJWT(payload) {
  return `${btoa(JSON.stringify({ alg: 'HS256', typ: 'JWT' }))}.${btoa(JSON.stringify(payload))}.mock_signature`
}

export function stripPassword(ds) {
  const { password, ...rest } = ds
  return rest
}

export function dsName(id) {
  const ds = dataSources.find(d => d.id === id)
  return ds ? ds.name : '未知数据源'
}

export function stToDict(t) {
  return {
    id: t.id, name: t.name, datasource_id: t.datasource_id,
    datasource_name: dsName(t.datasource_id),
    mode: t.mode, target_table: t.target_table,
    primary_key: t.primary_key, incremental_field: t.incremental_field,
    frequency: t.frequency, cron_expression: t.cron_expression,
    status: t.status,
    last_run_at: t.last_run_at, next_run_at: t.next_run_at,
    created_at: t.created_at, updated_at: t.updated_at,
  }
}
