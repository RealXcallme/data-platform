import request from '@/utils/request'

// 顶层"协作空间"页面读取审计/公告等聚合视图
// V1.0：暂用工作空间公告聚合作为顶层公告流（如有多个工作空间合并第一页）
export const collaborationService = {
  // 列出所有可见 workspaces，再聚合最新公告
  async listAnnouncements({ page = 1, pageSize = 20 } = {}) {
    const wsRes = await request.get('/workspaces/', { params: { page: 1, page_size: 20 } })
    const list = wsRes?.items || wsRes || []
    const all = []
    for (const ws of list) {
      try {
        const r = await request.get(`/workspaces/${ws.id}/announcements/`, {
          params: { page: 1, page_size: pageSize },
        })
        const items = r?.items || r || []
        for (const a of items) all.push({ ...a, workspace_id: ws.id, workspace_name: ws.name })
      } catch (_) { /* ignore single ws failure */ }
    }
    all.sort((a, b) => (b.created_at || '').localeCompare(a.created_at || ''))
    const start = (page - 1) * pageSize
    return { items: all.slice(start, start + pageSize), total: all.length, page, page_size: pageSize }
  },
}
