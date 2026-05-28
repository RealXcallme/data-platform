import request from '@/utils/request'

export const notificationService = {
  listChannels: (params) => request.get('/notifications/channels/', { params }),
  getChannel: (id) => request.get(`/notifications/channels/${id}/`),
  createChannel: (data) => request.post('/notifications/channels/', data),
  updateChannel: (id, data) => request.put(`/notifications/channels/${id}/`, data),
  deleteChannel: (id) => request.delete(`/notifications/channels/${id}/`),
  testChannel: (id, data) => request.post(`/notifications/channels/${id}/test/`, data),
  send: (data) => request.post('/notifications/send/', data),
  listRecords: (params) => request.get('/notifications/records/', { params }),
}
