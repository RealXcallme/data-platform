import request from '@/utils/request'

export const monitoringService = {
  health: () => request.get('/monitoring/health/'),
  systemMetrics: () => request.get('/monitoring/metrics/system/'),
  apiMetrics: (params) => request.get('/monitoring/metrics/api/', { params }),
  scheduleStatus: () => request.get('/monitoring/schedule/status/'),
  notificationStatus: () => request.get('/monitoring/notification/status/'),
  healthCheckSources: () => request.get('/monitoring/health-check/sources'),
  systemHeartbeat: () => request.get('/monitoring/system/heartbeat'),
  systemLogs: (params) => request.get('/monitoring/system/logs', { params }),
}
