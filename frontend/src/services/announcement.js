import request from '@/utils/request'

export const announcementService = {
  list: (params) => request.get('/announcements/', { params }),

  create: (data) => request.post('/announcements/', data),

  get: (id) => request.get(`/announcements/${id}/`),

  update: (id, data) => request.put(`/announcements/${id}/`, data),

  archive: (id) => request.delete(`/announcements/${id}/`),

  getStats: (id) => request.get(`/announcements/${id}/stats/`),

  myList: (params) => request.get('/announcements/my/', { params }),

  markRead: (id) => request.post(`/announcements/${id}/read/`),

  confirmReceipt: (id, data) => request.post(`/announcements/${id}/receipt/`, data || {}),
}
