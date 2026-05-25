import request from '@/utils/request'

export const analyticsService = {
  listDashboards: (params) => request.get('/dashboards/', { params }),
  getDashboard: (id) => request.get(`/dashboards/${id}/`),
  createDashboard: (data) => request.post('/dashboards/', data),
  updateDashboard: (id, data) => request.put(`/dashboards/${id}/`, data),
  deleteDashboard: (id) => request.delete(`/dashboards/${id}/`),
  listWidgets: (dashboardId) => request.get(`/dashboards/${dashboardId}/widgets/`),
  createWidget: (dashboardId, data) => request.post(`/dashboards/${dashboardId}/widgets/`, data),
  updateWidget: (id, data) => request.put(`/widgets/${id}/`, data),
  deleteWidget: (id) => request.delete(`/widgets/${id}/`),
  getWidgetData: (id) => request.post(`/widgets/${id}/data/`),
}
