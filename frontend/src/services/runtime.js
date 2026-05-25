import request from '@/utils/request'

export const runService = {
  execute: (flowId) => request.post(`/etl-flows/${flowId}/run/`),
  get: (runId) => request.get(`/etl-runs/${runId}/`),
  getGraph: (runId) => request.get(`/etl-runs/${runId}/graph/`),
}
