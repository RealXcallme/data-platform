import request from '@/utils/request'

export const etlService = {
  list: (params) => request.get('/etl-flows/', { params }),
  get: (id) => request.get(`/etl-flows/${id}/`),
  create: (data) => request.post('/etl-flows/', data),
  update: (id, data) => request.put(`/etl-flows/${id}/`, data),
  delete: (id) => request.delete(`/etl-flows/${id}/`),
  validate: (id) => request.post(`/etl-flows/${id}/validate/`),
}
