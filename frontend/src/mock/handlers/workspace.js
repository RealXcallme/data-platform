// Workspace mock handlers
import { workspaceSeeds, workspaceMemberSeeds, workspaceAnnouncementSeeds, workspaceCommentSeeds, workspaceTaskSeeds, workspaceResourceSeeds } from '../data'
import { delay, ok, fail } from '../store'

let wsNextId = Math.max(...workspaceSeeds.map(w => w.id), 0) + 1
let memNextId = Math.max(...workspaceMemberSeeds.map(m => m.id), 0) + 1
let annNextId = Math.max(...workspaceAnnouncementSeeds.map(a => a.id), 0) + 1
let comNextId = Math.max(...workspaceCommentSeeds.map(c => c.id), 0) + 1
let tskNextId = Math.max(...workspaceTaskSeeds.map(t => t.id), 0) + 1
let resNextId = Math.max(...workspaceResourceSeeds.map(r => r.id), 0) + 1

let workspaces = workspaceSeeds.map(w => ({ ...w }))
let members = workspaceMemberSeeds.map(m => ({ ...m }))
let announcements = workspaceAnnouncementSeeds.map(a => ({ ...a }))
let comments = workspaceCommentSeeds.map(c => ({ ...c }))
let tasks = workspaceTaskSeeds.map(t => ({ ...t }))
let resources = workspaceResourceSeeds.map(r => ({ ...r }))

function wsCounts(wsId) {
  return { member_count: members.filter(m => m.workspace_id === wsId).length, announcement_count: announcements.filter(a => a.workspace_id === wsId).length }
}

export function matchWorkspace(method, url) {
  // ============ Workspace CRUD ============
  if (method === 'GET' && url === '/workspaces/') {
    return async (config) => {
      const params = config.params || {}
      const search = (params.search || '').toLowerCase()
      const page = parseInt(params.page) || 1; const ps = parseInt(params.page_size) || 20
      let filtered = [...workspaces]
      if (search) filtered = filtered.filter(w => w.name.toLowerCase().includes(search) || w.description.toLowerCase().includes(search))
      const total = filtered.length; const start = (page - 1) * ps
      const items = filtered.slice(start, start + ps).map(w => ({ ...w, ...wsCounts(w.id) }))
      await delay(150); return [200, ok({ items, total, page, page_size: ps })]
    }
  }

  if (method === 'POST' && url === '/workspaces/') {
    return async (config) => {
      const body = JSON.parse(config.data || '{}')
      if (!body.name?.trim()) return [400, fail(400, '空间名称不能为空')]
      const w = { id: wsNextId++, name: body.name.trim(), description: body.description || '', status: 'active', created_by: body.created_by || 'admin', created_at: new Date().toISOString(), updated_at: new Date().toISOString() }
      workspaces.unshift(w); members.push({ id: memNextId++, workspace_id: w.id, username: w.created_by, role: 'owner', joined_at: new Date().toISOString() })
      await delay(150); return [201, ok({ ...w, ...wsCounts(w.id) }, '创建成功')]
    }
  }

  const wsDetail = url.match(/^\/workspaces\/(\d+)\/$/)
  if (method === 'GET' && wsDetail) {
    const id = parseInt(wsDetail[1]); const w = workspaces.find(x => x.id === id)
    if (!w) return async () => [404, fail(404, '不存在')]
    return async () => { await delay(100); return [200, ok({ ...w, ...wsCounts(id) })] }
  }

  const wsPut = url.match(/^\/workspaces\/(\d+)\/$/)
  if (method === 'PUT' && wsPut) {
    return async (config) => {
      const id = parseInt(wsPut[1]); const w = workspaces.find(x => x.id === id)
      if (!w) return [404, fail(404, '不存在')]
      const body = JSON.parse(config.data || '{}')
      if (body.name !== undefined) w.name = body.name
      if (body.description !== undefined) w.description = body.description
      w.updated_at = new Date().toISOString()
      await delay(150); return [200, ok({ ...w, ...wsCounts(id) }, '更新成功')]
    }
  }

  const wsDel = url.match(/^\/workspaces\/(\d+)\/$/)
  if (method === 'DELETE' && wsDel) {
    return async () => {
      const id = parseInt(wsDel[1]); const idx = workspaces.findIndex(x => x.id === id)
      if (idx === -1) return [404, fail(404, '不存在')]
      workspaces.splice(idx, 1); members = members.filter(m => m.workspace_id !== id); announcements = announcements.filter(a => a.workspace_id !== id); comments = comments.filter(c => c.workspace_id !== id); tasks = tasks.filter(t => t.workspace_id !== id); resources = resources.filter(r => r.workspace_id !== id)
      await delay(100); return [200, ok(null, '删除成功')]
    }
  }

  // ============ Members ============
  const memList = url.match(/^\/workspaces\/(\d+)\/members\/$/)
  if (method === 'GET' && memList) {
    const id = parseInt(memList[1]); const items = members.filter(m => m.workspace_id === id)
    return async () => { await delay(100); return [200, ok({ items, total: items.length })] }
  }
  if (method === 'POST' && memList) {
    return async (config) => {
      const id = parseInt(memList[1]); if (!workspaces.find(x => x.id === id)) return [404, fail(404, '不存在')]
      const body = JSON.parse(config.data || '{}'); const uname = (body.username || '').trim()
      if (!uname) return [400, fail(400, '用户名不能为空')]; if (members.find(m => m.workspace_id === id && m.username === uname)) return [400, fail(400, '已是成员')]
      const m = { id: memNextId++, workspace_id: id, username: uname, role: body.role || 'member', joined_at: new Date().toISOString() }
      members.push(m); await delay(150); return [201, ok(m, '添加成功')]
    }
  }

  const memDetail = url.match(/^\/workspaces\/(\d+)\/members\/(\d+)\/$/)
  if (method === 'DELETE' && memDetail) {
    return async () => {
      const mid = parseInt(memDetail[2]); const idx = members.findIndex(m => m.id === mid)
      if (idx === -1) return [404, fail(404, '成员不存在')]; members.splice(idx, 1)
      await delay(100); return [200, ok(null, '移除成功')]
    }
  }

  // ============ Announcements ============
  const annList = url.match(/^\/workspaces\/(\d+)\/announcements\/$/)
  if (method === 'GET' && annList) {
    const id = parseInt(annList[1])
    let items = announcements.filter(a => a.workspace_id === id)
    items.sort((a, b) => (b.pinned ? 1 : 0) - (a.pinned ? 1 : 0) || new Date(b.created_at) - new Date(a.created_at))
    return async () => { await delay(100); return [200, ok({ items, total: items.length })] }
  }
  if (method === 'POST' && annList) {
    return async (config) => {
      const id = parseInt(annList[1]); if (!workspaces.find(x => x.id === id)) return [404, fail(404, '不存在')]
      const body = JSON.parse(config.data || '{}'); if (!body.title?.trim()) return [400, fail(400, '标题不能为空')]
      const a = { id: annNextId++, workspace_id: id, title: body.title, content: body.content || '', author: body.author || 'admin', pinned: body.pinned || false, created_at: new Date().toISOString(), updated_at: new Date().toISOString() }
      announcements.unshift(a); await delay(150); return [201, ok(a, '发布成功')]
    }
  }

  const annDetail = url.match(/^\/workspaces\/(\d+)\/announcements\/(\d+)\/$/)
  if (method === 'PUT' && annDetail) {
    return async (config) => {
      const aid = parseInt(annDetail[2]); const a = announcements.find(x => x.id === aid)
      if (!a) return [404, fail(404, '不存在')]; const body = JSON.parse(config.data || '{}')
      if (body.title !== undefined) a.title = body.title; if (body.content !== undefined) a.content = body.content; if (body.pinned !== undefined) a.pinned = body.pinned
      a.updated_at = new Date().toISOString(); await delay(150); return [200, ok(a, '更新成功')]
    }
  }
  if (method === 'DELETE' && annDetail) {
    return async () => { const aid = parseInt(annDetail[2]); announcements = announcements.filter(a => a.id !== aid); await delay(100); return [200, ok(null, '删除成功')] }
  }

  // ============ Comments ============
  const comList = url.match(/^\/workspaces\/(\d+)\/comments\/$/)
  if (method === 'GET' && comList) {
    const id = parseInt(comList[1]); let items = comments.filter(c => c.workspace_id === id)
    return async () => { await delay(100); return [200, ok({ items, total: items.length })] }
  }
  if (method === 'POST' && comList) {
    return async (config) => {
      const id = parseInt(comList[1]); if (!workspaces.find(x => x.id === id)) return [404, fail(404, '不存在')]
      const body = JSON.parse(config.data || '{}'); if (!body.content?.trim()) return [400, fail(400, '内容不能为空')]
      const c = { id: comNextId++, workspace_id: id, resource_type: body.resource_type || 'task', resource_id: body.resource_id || 1, content: body.content, author: body.author || 'admin', parent_id: body.parent_id || null, created_at: new Date().toISOString() }
      comments.unshift(c); await delay(150); return [201, ok(c, '评论成功')]
    }
  }

  // ============ Tasks ============
  const tskList = url.match(/^\/workspaces\/(\d+)\/tasks\/$/)
  if (method === 'GET' && tskList) {
    const id = parseInt(tskList[1]); let items = tasks.filter(t => t.workspace_id === id)
    return async () => { await delay(100); return [200, ok({ items, total: items.length })] }
  }
  if (method === 'POST' && tskList) {
    return async (config) => {
      const id = parseInt(tskList[1]); if (!workspaces.find(x => x.id === id)) return [404, fail(404, '不存在')]
      const body = JSON.parse(config.data || '{}'); if (!body.title?.trim()) return [400, fail(400, '标题不能为空')]
      const t = { id: tskNextId++, workspace_id: id, title: body.title, description: body.description || '', assignee: body.assignee || '', status: body.status || 'todo', priority: body.priority || 'medium', due_date: body.due_date || null, created_by: body.created_by || 'admin', created_at: new Date().toISOString(), updated_at: new Date().toISOString() }
      tasks.unshift(t); await delay(150); return [201, ok(t, '创建成功')]
    }
  }

  const tskDetail = url.match(/^\/workspaces\/(\d+)\/tasks\/(\d+)\/$/)
  if (method === 'PUT' && tskDetail) {
    return async (config) => {
      const tid = parseInt(tskDetail[2]); const t = tasks.find(x => x.id === tid)
      if (!t) return [404, fail(404, '不存在')]; const body = JSON.parse(config.data || '{}')
      const fields = ['title', 'description', 'assignee', 'status', 'priority']; fields.forEach(f => { if (body[f] !== undefined) t[f] = body[f] })
      if (body.due_date !== undefined) t.due_date = body.due_date
      t.updated_at = new Date().toISOString(); await delay(150); return [200, ok(t, '更新成功')]
    }
  }
  if (method === 'DELETE' && tskDetail) {
    return async () => { const tid = parseInt(tskDetail[2]); tasks = tasks.filter(t => t.id !== tid); await delay(100); return [200, ok(null, '删除成功')] }
  }

  // ============ Resources ============
  const resList = url.match(/^\/workspaces\/(\d+)\/resources\/$/)
  if (method === 'GET' && resList) {
    const id = parseInt(resList[1]); const items = resources.filter(r => r.workspace_id === id)
    return async () => { await delay(100); return [200, ok({ items, total: items.length })] }
  }
  if (method === 'POST' && resList) {
    return async (config) => {
      const id = parseInt(resList[1]); if (!workspaces.find(x => x.id === id)) return [404, fail(404, '不存在')]
      const body = JSON.parse(config.data || '{}'); if (!body.resource_name?.trim()) return [400, fail(400, '资源名称必填')]
      const r = { id: resNextId++, workspace_id: id, resource_type: body.resource_type || 'dashboard', resource_id: body.resource_id || 1, resource_name: body.resource_name, shared_by: body.shared_by || 'admin', shared_at: new Date().toISOString() }
      resources.unshift(r); await delay(150); return [201, ok(r, '共享成功')]
    }
  }

  const resDetail = url.match(/^\/workspaces\/(\d+)\/resources\/(\d+)\/$/)
  if (method === 'DELETE' && resDetail) {
    return async () => { const rid = parseInt(resDetail[2]); resources = resources.filter(r => r.id !== rid); await delay(100); return [200, ok(null, '取消共享')] }
  }

  return null
}
