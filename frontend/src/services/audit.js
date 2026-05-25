import request from '@/utils/request'

export const auditService = {
  list: (params) => request.get('/audit-logs/', { params }),
}
