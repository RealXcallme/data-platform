import request from '@/utils/request'

export const analysisService = {
  overview: () => request.get('/analysis/overview/'),
  trends: (params) => request.get('/analysis/trends/', { params }),
  recentActivity: (params) => request.get('/analysis/recent-activity/', { params }),
  lineageData: (params) => request.get('/analysis/lineage/data', { params }),
  metadataScan: () => request.get('/analysis/lineage/metadata/scan'),
  performance: (data) => request.get('/analysis/performance/analysis', { params: data }),
  queryPlan: (queryId) => request.get('/analysis/query-plan/', { params: { query_id: queryId } }),
  dashboardData: (params) => request.get('/analysis/dashboard/data', { params }),
  auditLogs: (params) => request.get('/analysis/audit/logs', { params }),
}
