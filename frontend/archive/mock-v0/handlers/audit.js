import { auditLogSeeds } from '../data'
import { delay, ok, fail } from '../store'

let logs = auditLogSeeds.map(l => ({ ...l }))

export function matchAudit(method, url) {
  if (method === 'GET' && url === '/audit-logs/') {
    return async (config) => {
      const params = config.params || {}
      const module = params.module || ''
      const action = params.action || ''
      const operator = params.operator || ''
      const status = params.status || ''
      const methodF = params.method || ''
      const startDate = params.start_date || ''
      const endDate = params.end_date || ''
      const page = parseInt(params.page) || 1
      const pageSize = parseInt(params.page_size) || 20

      let filtered = [...logs]
      if (module)   filtered = filtered.filter(l => l.module === module)
      if (action)   filtered = filtered.filter(l => l.action === action)
      if (operator) filtered = filtered.filter(l => l.operator.toLowerCase().includes(operator.toLowerCase()))
      if (status)   filtered = filtered.filter(l => l.status === status)
      if (methodF)  filtered = filtered.filter(l => l.method === methodF)
      if (startDate) filtered = filtered.filter(l => l.created_at >= startDate)
      if (endDate)   filtered = filtered.filter(l => l.created_at <= endDate + 'T23:59:59Z')

      const total = filtered.length
      const start = (page - 1) * pageSize
      const items = filtered.slice(start, start + pageSize)

      await delay(150)
      return [200, ok({ items, total, page, page_size: pageSize })]
    }
  }
  return null
}
