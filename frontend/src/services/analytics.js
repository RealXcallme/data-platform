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
  getWidgetData: (id) => request.get(`/widgets/${id}/data/`),

  // B-12 — versions / exports / shares
  listVersions: (dashboardId) => request.get(`/dashboards/${dashboardId}/versions/`),
  saveVersion: (dashboardId, data) => request.post(`/dashboards/${dashboardId}/versions/`, data),
  diffVersion: (dashboardId, versionId, against) =>
    request.get(`/dashboards/${dashboardId}/versions/${versionId}/diff/`, { params: against ? { against } : {} }),
  rollbackVersion: (dashboardId, versionId) =>
    request.post(`/dashboards/${dashboardId}/versions/${versionId}/rollback/`),

  listExports: (dashboardId) => request.get(`/dashboards/${dashboardId}/exports/`),
  createExport: (dashboardId, format) => request.post(`/dashboards/${dashboardId}/exports/`, { format }),

  listShares: (dashboardId) => request.get(`/dashboards/${dashboardId}/shares/`),
  createShare: (dashboardId, data) => request.post(`/dashboards/${dashboardId}/shares/`, data),
  revokeShare: (dashboardId, shareId) => request.delete(`/dashboards/${dashboardId}/shares/${shareId}/`),
}

export const templateService = {
  list: () => request.get('/data/templates/library/'),
  create: (data) => request.post('/data/templates/', data),
  apply: (data) => request.post('/data/templates/apply/', data),
}
