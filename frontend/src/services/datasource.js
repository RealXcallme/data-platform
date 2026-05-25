import request from '@/utils/request'

export const dataSourceService = {
  list: (params) => request.get('/datasources/', { params }),
  get: (id) => request.get(`/datasources/${id}/`),
  create: (data) => request.post('/datasources/', data),
  update: (id, data) => request.put(`/datasources/${id}/`, data),
  delete: (id) => request.delete(`/datasources/${id}/`),
  testConnection: (id) => request.post(`/datasources/${id}/test/`),
  healthCheck: () => request.get('/datasources/health/')
}
