import request from '@/utils/request'

const resourceAccessService = {
  list(params) {
    return request.get('/resource-access-rules/', { params })
  },
  get(id) {
    return request.get(`/resource-access-rules/${id}/`)
  },
  create(data) {
    return request.post('/resource-access-rules/', data)
  },
  update(id, data) {
    return request.put(`/resource-access-rules/${id}/`, data)
  },
  patch(id, data) {
    return request.patch(`/resource-access-rules/${id}/`, data)
  },
  delete(id) {
    return request.delete(`/resource-access-rules/${id}/`)
  },
}

export default resourceAccessService
