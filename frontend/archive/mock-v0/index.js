// Mock 入口 —— 仅负责安装拦截器 + 路由分发
// 具体 handler 逻辑在 handlers/*.js，共享状态在 store.js
import { authRoutes } from './handlers/auth'
import { datasourceRoutes, matchDatasource } from './handlers/datasource'
import { matchSync } from './handlers/sync'
import { matchExecution } from './handlers/execution'
import { matchETL } from './handlers/etl'
import { matchRuntime } from './handlers/runtime'
import { matchAnalytics } from './handlers/analytics'
import { matchWorkspace } from './handlers/workspace'
import { matchAudit } from './handlers/audit'

// 静态路由表
const staticRoutes = {
  ...authRoutes,
  ...datasourceRoutes,
}

// 动态路由匹配器（按 URL 前缀优先级）
const dynamicMatchers = [matchDatasource, matchSync, matchExecution, matchETL, matchRuntime, matchAnalytics, matchWorkspace, matchAudit]

export function installMock(requestInstance) {
  const isMockEnabled = process.env.VUE_APP_MOCK_ENABLED === 'true'
  if (!isMockEnabled) return

  console.log('[Mock] Enabled. VUE_APP_MOCK_ENABLED=true')

  requestInstance.interceptors.request.use(async (config) => {
    const method = config.method.toUpperCase()
    const url = config.url

    // 1. 精确匹配
    const key = `${method} ${url}`
    if (staticRoutes[key]) {
      console.log(`[Mock] ${key}`)
      const [status, data] = await staticRoutes[key](config)
      return Promise.resolve({ status, statusText: status >= 200 && status < 300 ? 'OK' : 'Error', data, headers: {}, config })
    }

    // 2. 动态匹配
    for (const matcher of dynamicMatchers) {
      const handler = matcher(method, url)
      if (handler) {
        console.log(`[Mock] ${method} ${url}`)
        const [status, data] = await handler(config)
        return Promise.resolve({ status, statusText: status >= 200 && status < 300 ? 'OK' : 'Error', data, headers: {}, config })
      }
    }

    // 3. 未匹配 → 走真实请求
    return config
  }, error => Promise.reject(error))
}
