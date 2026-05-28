import request from '@/utils/request'

export const scheduleService = {
  list: (params) => request.get('/schedules/', { params }),
  get: (id) => request.get(`/schedules/${id}/`),
  create: (data) => request.post('/schedules/', data),
  update: (id, data) => request.put(`/schedules/${id}/`, data),
  delete: (id) => request.delete(`/schedules/${id}/`),
  enable: (id) => request.post(`/schedules/${id}/enable/`),
  disable: (id) => request.post(`/schedules/${id}/disable/`),
  trigger: (id) => request.post(`/schedules/${id}/trigger/`),
  listExecutions: (id, params) => request.get(`/schedules/${id}/executions/`, { params }),
}
