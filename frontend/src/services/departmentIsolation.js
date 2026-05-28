import request from '@/utils/request'

const departmentIsolationService = {
  list(params) {
    return request.get('/department-isolation-policies/', { params })
  },
  get(id) {
    return request.get(`/department-isolation-policies/${id}/`)
  },
  create(data) {
    return request.post('/department-isolation-policies/', data)
  },
  update(id, data) {
    return request.put(`/department-isolation-policies/${id}/`, data)
  },
  patch(id, data) {
    return request.patch(`/department-isolation-policies/${id}/`, data)
  },
  delete(id) {
    return request.delete(`/department-isolation-policies/${id}/`)
  },
}

export default departmentIsolationService
