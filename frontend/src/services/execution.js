import request from '@/utils/request'

// 执行任务统计 / 趋势 / 列表 —— 来自 sync.execution_urls 真实接口
export const executionService = {
  getStats: () => request.get('/executions/stats/'),
  getTrends: (params) => request.get('/executions/trends/', { params }),
  list: (params) => request.get('/executions/', { params }),
}
