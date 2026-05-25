// DataSource mock handlers
import {
  dataSources, nextDsId, syncTasks, syncRuns,
  delay, ok, fail, stripPassword,
} from '../store'

// 静态路由
export const datasourceRoutes = {
  'GET /datasources/': async (config) => {
    const params = config.params || {}
    const search = (params.search || '').toLowerCase()
    const type = params.type || ''
    const status = params.status || ''
    const page = parseInt(params.page) || 1
    const pageSize = parseInt(params.page_size) || 20

    let filtered = [...dataSources]
    if (search) filtered = filtered.filter(d => d.name.toLowerCase().includes(search) || d.host.toLowerCase().includes(search))
    if (type)   filtered = filtered.filter(d => d.type === type)
    if (status) filtered = filtered.filter(d => d.status === status)

    const total = filtered.length
    const start = (page - 1) * pageSize
    const items = filtered.slice(start, start + pageSize).map(stripPassword)

    await delay(150)
    return [200, ok({ items, total, page, page_size: pageSize })]
  },

  'GET /datasources/health/': async () => {
    const items = dataSources.map(d => ({ id: d.id, name: d.name, type: d.type, status: d.status, host: d.host, port: d.port }))
    const healthy = items.filter(d => d.status === 'healthy').length
    const abnormal = items.filter(d => d.status === 'abnormal').length
    const unknown = items.filter(d => d.status === 'unknown').length
    await delay(100)
    return [200, ok({ items, total: items.length, healthy, abnormal, unknown })]
  },
}

// 动态路由匹配
export function matchDatasource(method, url) {
  // GET /datasources/:id
  const dsDetail = url.match(/^\/datasources\/(\d+)\/$/)
  if (method === 'GET' && dsDetail) {
    const id = parseInt(dsDetail[1])
    const ds = dataSources.find(d => d.id === id)
    if (!ds) return async () => [404, fail(404, '数据源不存在')]
    return async () => { await delay(100); return [200, ok(stripPassword(ds))] }
  }

  // POST /datasources/
  if (method === 'POST' && url === '/datasources/') {
    return async (config) => {
      const body = JSON.parse(config.data || '{}')
      if (!body.name || !body.type || !body.host) {
        return [400, fail(400, '名称、类型、主机地址为必填', [{ field: !body.name ? 'name' : !body.type ? 'type' : 'host', message: '必填' }])]
      }
      const ds = {
        id: nextDsId++,
        name: body.name, type: body.type, host: body.host,
        port: body.port || 0, database: body.database || '',
        username: body.username || '', password: body.password || '',
        status: 'unknown', description: body.description || '',
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString()
      }
      dataSources.unshift(ds)
      await delay(150)
      return [201, ok(stripPassword(ds), '创建成功')]
    }
  }

  // PUT /datasources/:id/
  const dsPut = url.match(/^\/datasources\/(\d+)\/$/)
  if (method === 'PUT' && dsPut) {
    return async (config) => {
      const id = parseInt(dsPut[1])
      const ds = dataSources.find(d => d.id === id)
      if (!ds) return [404, fail(404, '数据源不存在')]
      const body = JSON.parse(config.data || '{}')
      const fields = ['name', 'type', 'host', 'database', 'username', 'description', 'status']
      fields.forEach(f => { if (body[f] !== undefined && body[f] !== null) ds[f] = body[f] })
      if (body.port !== undefined && body.port !== null) ds.port = body.port
      if (body.password !== undefined && body.password !== '') ds.password = body.password
      ds.updated_at = new Date().toISOString()
      await delay(150)
      return [200, ok(stripPassword(ds), '更新成功')]
    }
  }

  // DELETE /datasources/:id/
  const dsDel = url.match(/^\/datasources\/(\d+)\/$/)
  if (method === 'DELETE' && dsDel) {
    return async () => {
      const id = parseInt(dsDel[1])
      const idx = dataSources.findIndex(d => d.id === id)
      if (idx === -1) return [404, fail(404, '数据源不存在')]
      dataSources.splice(idx, 1)
      // CASCADE
      for (let i = syncRuns.length - 1; i >= 0; i--) {
        const task = syncTasks.find(t => t.id === syncRuns[i].task_id)
        if (task && task.datasource_id === id) syncRuns.splice(i, 1)
      }
      for (let i = syncTasks.length - 1; i >= 0; i--) {
        if (syncTasks[i].datasource_id === id) syncTasks.splice(i, 1)
      }
      await delay(100)
      return [200, ok(null, '删除成功')]
    }
  }

  // POST /datasources/:id/test/
  const dsTest = url.match(/^\/datasources\/(\d+)\/test\/$/)
  if (method === 'POST' && dsTest) {
    return async () => {
      const id = parseInt(dsTest[1])
      const ds = dataSources.find(d => d.id === id)
      if (!ds) return [404, fail(404, '数据源不存在')]
      await delay(300)
      const latency = Math.floor(Math.random() * 50) + 5
      return [200, ok({
        datasource_id: ds.id, datasource_name: ds.name,
        type: ds.type, host: ds.host, port: ds.port,
        reachable: true, latency_ms: latency,
        message: `${ds.type} 连接正常 (${ds.host}:${ds.port})`
      }, '连接测试通过')]
    }
  }

  return null
}
