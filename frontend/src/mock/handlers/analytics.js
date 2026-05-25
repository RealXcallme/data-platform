// Analytics mock handlers
import { dashboardSeeds, widgetSeeds } from '../data'
import { delay, ok, fail } from '../store'

let nextDbId = Math.max(...dashboardSeeds.map(d => d.id), 0) + 1
let nextWId = Math.max(...widgetSeeds.map(w => w.id), 0) + 1
let dashboards = dashboardSeeds.map(d => ({ ...d }))
let widgets = widgetSeeds.map(w => ({ ...w }))

export function matchAnalytics(method, url) {
  // ======== Dashboard list ========
  if (method === 'GET' && url === '/dashboards/') {
    return async (config) => {
      const params = config.params || {}
      const search = (params.search || '').toLowerCase()
      const page = parseInt(params.page) || 1
      const pageSize = parseInt(params.page_size) || 20
      let filtered = [...dashboards]
      if (search) filtered = filtered.filter(d => d.name.toLowerCase().includes(search) || d.description.toLowerCase().includes(search))
      const total = filtered.length
      const start = (page - 1) * pageSize
      const items = filtered.slice(start, start + pageSize).map(d => ({
        ...d, widget_count: widgets.filter(w => w.dashboard_id === d.id).length
      }))
      await delay(150)
      return [200, ok({ items, total, page, page_size: pageSize })]
    }
  }

  // POST /dashboards/
  if (method === 'POST' && url === '/dashboards/') {
    return async (config) => {
      const body = JSON.parse(config.data || '{}')
      if (!body.name?.trim()) return [400, fail(400, '看板名称不能为空')]
      const d = { id: nextDbId++, name: body.name.trim(), description: body.description || '', status: 'draft', layout_json: body.layout_json || {}, created_at: new Date().toISOString(), updated_at: new Date().toISOString() }
      dashboards.unshift(d)
      await delay(150)
      return [201, ok({ ...d, widget_count: 0, widgets: [] }, '创建成功')]
    }
  }

  // GET /dashboards/:id
  const dbDetail = url.match(/^\/dashboards\/(\d+)\/$/)
  if (method === 'GET' && dbDetail) {
    const id = parseInt(dbDetail[1])
    const d = dashboards.find(x => x.id === id)
    if (!d) return async () => [404, fail(404, '看板不存在')]
    const ws = widgets.filter(w => w.dashboard_id === id)
    return async () => { await delay(100); return [200, ok({ ...d, widget_count: ws.length, widgets: ws })] }
  }

  // PUT /dashboards/:id/
  const dbPut = url.match(/^\/dashboards\/(\d+)\/$/)
  if (method === 'PUT' && dbPut) {
    return async (config) => {
      const id = parseInt(dbPut[1])
      const d = dashboards.find(x => x.id === id)
      if (!d) return [404, fail(404, '看板不存在')]
      const body = JSON.parse(config.data || '{}')
      if (body.name !== undefined) d.name = body.name
      if (body.description !== undefined) d.description = body.description
      d.updated_at = new Date().toISOString()
      const ws = widgets.filter(w => w.dashboard_id === id)
      await delay(150)
      return [200, ok({ ...d, widget_count: ws.length, widgets: ws }, '更新成功')]
    }
  }

  // DELETE /dashboards/:id/
  const dbDel = url.match(/^\/dashboards\/(\d+)\/$/)
  if (method === 'DELETE' && dbDel) {
    return async () => {
      const id = parseInt(dbDel[1])
      const idx = dashboards.findIndex(x => x.id === id)
      if (idx === -1) return [404, fail(404, '看板不存在')]
      dashboards.splice(idx, 1)
      widgets = widgets.filter(w => w.dashboard_id !== id)
      await delay(100)
      return [200, ok(null, '删除成功')]
    }
  }

  // ======== Widget list ========
  const wList = url.match(/^\/dashboards\/(\d+)\/widgets\/$/)
  if (method === 'GET' && wList) {
    const dbId = parseInt(wList[1])
    const items = widgets.filter(w => w.dashboard_id === dbId)
    return async () => { await delay(100); return [200, ok({ items, total: items.length })] }
  }

  if (method === 'POST' && wList) {
    return async (config) => {
      const dbId = parseInt(wList[1])
      if (!dashboards.find(x => x.id === dbId)) return [404, fail(404, '看板不存在')]
      const body = JSON.parse(config.data || '{}')
      if (!body.title?.trim()) return [400, fail(400, '图表标题不能为空')]
      if (!['line', 'bar', 'pie'].includes(body.chart_type)) return [400, fail(400, '无效图表类型')]
      const w = { id: nextWId++, dashboard_id: dbId, title: body.title.trim(), chart_type: body.chart_type, data_source_type: 'mock', config_json: body.config_json || {}, position: body.position ?? widgets.filter(x => x.dashboard_id === dbId).length, created_at: new Date().toISOString(), updated_at: new Date().toISOString() }
      widgets.push(w)
      await delay(150)
      return [201, ok(w, '创建成功')]
    }
  }

  // ======== Widget detail ========
  const wDetail = url.match(/^\/widgets\/(\d+)\/$/)
  if (method === 'PUT' && wDetail) {
    return async (config) => {
      const id = parseInt(wDetail[1])
      const w = widgets.find(x => x.id === id)
      if (!w) return [404, fail(404, '图表不存在')]
      const body = JSON.parse(config.data || '{}')
      if (body.title !== undefined) w.title = body.title
      if (body.chart_type !== undefined) { if (!['line', 'bar', 'pie'].includes(body.chart_type)) return [400, fail(400, '无效图表类型')]; w.chart_type = body.chart_type }
      if (body.position !== undefined) w.position = body.position
      w.updated_at = new Date().toISOString()
      await delay(150)
      return [200, ok(w, '更新成功')]
    }
  }

  if (method === 'DELETE' && wDetail) {
    return async () => {
      const id = parseInt(wDetail[1])
      const idx = widgets.findIndex(x => x.id === id)
      if (idx === -1) return [404, fail(404, '图表不存在')]
      widgets.splice(idx, 1)
      await delay(100)
      return [200, ok(null, '删除成功')]
    }
  }

  // POST /widgets/:id/data/
  const wData = url.match(/^\/widgets\/(\d+)\/data\/$/)
  if (method === 'POST' && wData) {
    return async () => {
      const id = parseInt(wData[1])
      const w = widgets.find(x => x.id === id)
      if (!w) return [404, fail(404, '图表不存在')]
      const months = ['1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月','12月']
      let data
      if (w.chart_type === 'line') {
        data = { chart_type:'line', title:w.title, xAxis:{type:'category',data:months}, series:[{name:'数值',type:'line',smooth:true,data:months.map(()=>Math.floor(Math.random()*500)+50)}]}
      } else if (w.chart_type === 'bar') {
        const cats = ['华北','华南','华东','西部','华中']
        data = { chart_type:'bar', title:w.title, xAxis:{type:'category',data:cats}, series:[{name:w.title,type:'bar',data:cats.map(()=>Math.floor(Math.random()*800)+200)}]}
      } else {
        data = { chart_type:'pie', title:w.title, series:[{type:'pie',radius:'60%',data:[{name:'A',value:Math.floor(Math.random()*500)+100},{name:'B',value:Math.floor(Math.random()*500)+100},{name:'C',value:Math.floor(Math.random()*500)+100},{name:'D',value:Math.floor(Math.random()*500)+100}]}]}
      }
      await delay(200)
      return [200, ok(data)]
    }
  }

  return null
}
