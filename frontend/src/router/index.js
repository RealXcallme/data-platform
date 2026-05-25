import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '@/layouts/MainLayout.vue'
import { getToken } from '@/utils/request'
import { PERMISSIONS } from '@/constants/permissions'

// 业务页面 —— 需要登录、包裹在 MainLayout 中
const businessRoutes = [
  {
    path: '',
    name: 'dataSourceHealth',
    component: () => import('@/views/DataSourceHealth.vue'),
    meta: { title: '数据源健康检查' }
  },
  {
    path: 'dashboard',
    name: 'dashboard',
    component: () => import('@/views/HomeView.vue'),
    meta: { title: '仪表盘' }
  },
  {
    path: 'datasources',
    name: 'datasources',
    component: () => import('@/views/datasource/DataSourceList.vue'),
    meta: { title: '数据源管理', permissions: [PERMISSIONS.DATASOURCE_VIEW] }
  },
  {
    path: 'sync-tasks',
    name: 'syncTasks',
    component: () => import('@/views/sync/SyncTaskList.vue'),
    meta: { title: '同步任务', permissions: [PERMISSIONS.SYNC_VIEW] }
  },
  {
    path: 'executions',
    name: 'executions',
    component: () => import('@/views/execution/ExecutionMonitor.vue'),
    meta: { title: '执行监控', permissions: [PERMISSIONS.EXECUTION_VIEW] }
  },
  {
    path: 'dashboards',
    name: 'dashboards',
    component: () => import('@/views/analytics/DashboardList.vue'),
    meta: { title: '分析看板', permissions: [PERMISSIONS.DASHBOARD_VIEW] }
  },
  {
    path: 'dashboards/:id',
    name: 'dashboardDetail',
    component: () => import('@/views/analytics/DashboardDetail.vue'),
    meta: { title: '看板详情', permissions: [PERMISSIONS.DASHBOARD_VIEW] }
  },
  {
    path: 'workspaces',
    name: 'workspaces',
    component: () => import('@/views/collaboration/WorkspaceList.vue'),
    meta: { title: '团队协同', permissions: [PERMISSIONS.WORKSPACE_VIEW] }
  },
  {
    path: 'workspaces/:id',
    name: 'workspaceDetail',
    component: () => import('@/views/collaboration/WorkspaceDetail.vue'),
    meta: { title: '工作空间', permissions: [PERMISSIONS.WORKSPACE_VIEW] }
  },
  {
    path: 'audit-logs',
    name: 'auditLogs',
    component: () => import('@/views/audit/AuditLogList.vue'),
    meta: { title: '审计日志', permissions: [PERMISSIONS.AUDIT_VIEW] }
  },
  {
    path: 'etl-flows',
    name: 'etlFlows',
    component: () => import('@/views/etl/ETLFlowList.vue'),
    meta: { title: 'ETL 流程', permissions: [PERMISSIONS.ETL_VIEW] }
  },
  {
    path: 'etl-flows/:id/design',
    name: 'etlFlowDesign',
    component: () => import('@/views/etl/FlowDesigner.vue'),
    meta: { title: '流程设计器', permissions: [PERMISSIONS.ETL_VIEW] }
  },
  {
    path: 'etl-runs/:id',
    name: 'etlFlowRuntime',
    component: () => import('@/views/etl/FlowRuntime.vue'),
    meta: { title: '运行详情', permissions: [PERMISSIONS.RUNTIME_VIEW] }
  },
  {
    path: 'credential',
    name: 'credential',
    component: () => import('@/views/CredentialManagement.vue'),
    meta: { title: '连接凭证安全管理' }
  },
  {
    path: 'clean-flow',
    name: 'cleanFlow',
    component: () => import('@/views/CleanFlowDesign.vue'),
    meta: { title: '清洗流程设计' }
  },
  {
    path: 'clean-template',
    name: 'cleanTemplate',
    component: () => import('@/views/CleanTemplateApply.vue'),
    meta: { title: '清洗模板快速应用' }
  },
  {
    path: 'clean-design',
    name: 'cleanDesign',
    component: () => import('@/views/CleanDesign.vue'),
    meta: { title: '清洗设计' }
  },
  {
    path: 'field-lineage',
    name: 'fieldLineage',
    component: () => import('@/views/FieldLineage.vue'),
    meta: { title: '字段血缘与影响分析' }
  },
  {
    path: 'cron-task',
    name: 'cronTask',
    component: () => import('@/views/CronTaskCreate.vue'),
    meta: { title: 'Cron定时任务创建' }
  },
  {
    path: 'task-schedule',
    name: 'taskSchedule',
    component: () => import('@/views/TaskSchedule.vue'),
    meta: { title: '任务调度' }
  },
  {
    path: 'resource-quota',
    name: 'resourceQuota',
    component: () => import('@/views/ResourceQuota.vue'),
    meta: { title: '资源配额与隔离' }
  },
  {
    path: 'monitor-panel',
    name: 'monitorPanel',
    component: () => import('@/views/MonitorPanel.vue'),
    meta: { title: '实时运行监控面板' }
  },
  {
    path: 'alarm-notification',
    name: 'alarmNotification',
    component: () => import('@/views/AlarmNotification.vue'),
    meta: { title: '告警通知集成配置' }
  },
  {
    path: 'visualization',
    name: 'visualization',
    component: () => import('@/views/VisualizationAnalysis.vue'),
    meta: { title: '可视化分析' }
  },
  {
    path: 'data-source-binding',
    name: 'dataSourceBinding',
    component: () => import('@/views/DataSourceBinding.vue'),
    meta: { title: '数据源绑定与联合' }
  },
  {
    path: 'dynamic-drilldown',
    name: 'dynamicDrilldown',
    component: () => import('@/views/DynamicDrilldown.vue'),
    meta: { title: '动态下钻与联动' }
  },
  {
    path: 'cache-strategy',
    name: 'cacheStrategy',
    component: () => import('@/views/CacheStrategy.vue'),
    meta: { title: '实时刷新与缓存策略' }
  },
  {
    path: 'export-share',
    name: 'exportShare',
    component: () => import('@/views/ExportShare.vue'),
    meta: { title: '导出与分享控制' }
  },
  {
    path: 'role-permission',
    name: 'rolePermission',
    component: () => import('@/views/RolePermission.vue'),
    meta: { title: '角色与权限矩阵' }
  },
  {
    path: 'user-permission',
    name: 'userPermission',
    component: () => import('@/views/UserPermission.vue'),
    meta: { title: '用户权限' }
  },
  {
    path: 'resource-access',
    name: 'resourceAccess',
    component: () => import('@/views/ResourceAccessControl.vue'),
    meta: { title: '资源级访问控制' }
  },
  {
    path: 'sso-config',
    name: 'ssoConfig',
    component: () => import('@/views/SSOConfig.vue'),
    meta: { title: '身份与单点登录配置' }
  },
  {
    path: 'audit-log',
    name: 'auditLog',
    component: () => import('@/views/AuditLog.vue'),
    meta: { title: '操作日志审计报表' }
  },
  {
    path: 'dataset-share',
    name: 'datasetShare',
    component: () => import('@/views/DatasetShare.vue'),
    meta: { title: '数据集共享与权限' }
  },
  {
    path: 'comment-mention',
    name: 'commentMention',
    component: () => import('@/views/CommentMention.vue'),
    meta: { title: '评论与@提及机制' }
  },
  {
    path: 'task-assignment',
    name: 'taskAssignment',
    component: () => import('@/views/TaskAssignment.vue'),
    meta: { title: '任务分配与跟踪' }
  },
  {
    path: 'report-version',
    name: 'reportVersion',
    component: () => import('@/views/ReportVersion.vue'),
    meta: { title: '报告版本管理' }
  },
  {
    path: 'collaboration-space',
    name: 'collaborationSpace',
    component: () => import('@/views/CollaborationSpace.vue'),
    meta: { title: '协作空间公告' }
  },
  // ---- 占位页面（侧边栏引用但尚未实现） ----
  {
    path: 'sync-monitor',
    name: 'syncMonitor',
    component: () => import('@/views/NotImplemented.vue'),
    meta: { title: '同步监控' }
  },
  {
    path: 'settings',
    name: 'settings',
    component: () => import('@/views/NotImplemented.vue'),
    meta: { title: '系统设置' }
  },
  {
    path: 'workspace',
    name: 'workspace',
    component: () => import('@/views/NotImplemented.vue'),
    meta: { title: '工作空间' }
  },
  {
    path: 'discussion',
    name: 'discussion',
    component: () => import('@/views/NotImplemented.vue'),
    meta: { title: '讨论区' }
  }
]

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
    meta: { title: '登录', guest: true }
  },
  {
    path: '/forbidden',
    name: 'forbidden',
    component: () => import('@/views/errors/Forbidden.vue'),
    meta: { title: '无权限' }
  },
  {
    path: '/',
    component: MainLayout,
    children: businessRoutes
  },
  // 404
  {
    path: '/:pathMatch(.*)*',
    name: 'notFound',
    component: () => import('@/views/NotImplemented.vue'),
    meta: { title: '页面不存在' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0, behavior: 'smooth' }
  }
})

// ==================== 全局路由守卫 ====================
const WHITELIST = ['/login', '/forbidden']

router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title
    ? `${to.meta.title} - 大数据协同管理软件`
    : '大数据协同管理软件'

  const token = getToken()
  const isWhitelisted = WHITELIST.includes(to.path)

  if (token) {
    // 已登录：访问 /login 时重定向到首页
    if (to.path === '/login') {
      return next('/dashboard')
    }

    // 权限检查
    const requiredPerms = to.meta.permissions
    if (requiredPerms && requiredPerms.length > 0) {
      const role = localStorage.getItem('auth_role')
      // admin 全权限
      if (role !== 'admin') {
        const perms = JSON.parse(localStorage.getItem('auth_permissions') || '[]')
        const granted = requiredPerms.every(p => perms.includes(p))
        if (!granted) {
          return next('/forbidden')
        }
      }
    }

    return next()
  }

  // 未登录：白名单放行，其他跳转登录页
  if (isWhitelisted) {
    return next()
  }

  next(`/login?redirect=${encodeURIComponent(to.fullPath)}`)
})

export default router
