import request from '@/utils/request'

export const syncTaskService = {
  list: (params) => request.get('/sync-tasks/', { params }),
  get: (id) => request.get(`/sync-tasks/${id}/`),
  create: (data) => request.post('/sync-tasks/', data),
  update: (id, data) => request.put(`/sync-tasks/${id}/`, data),
  delete: (id) => request.delete(`/sync-tasks/${id}/`),
  enable: (id) => request.post(`/sync-tasks/${id}/enable/`),
  disable: (id) => request.post(`/sync-tasks/${id}/disable/`),
  execute: (id) => request.post(`/sync-tasks/${id}/execute/`),
  getHistory: (id) => request.get(`/sync-tasks/${id}/history/`),
}
