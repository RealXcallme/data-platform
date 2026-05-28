import { createRouter, createWebHistory } from 'vue-router'
import Layout from '@/layouts/MainLayout.vue'
import { filterMenuByRole } from '@/config/menu'

const routes = [
  { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue'), meta: { title: '登录' } },
  {
    path: '/',
    component: Layout,
    children: [
      { path: '', redirect: '/dashboard' },
      { path: 'dashboard', name: 'dashboard', component: () => import('@/views/Dashboard.vue'), meta: { title: '数据看板' } },
      { path: 'datasource', name: 'datasource', component: () => import('@/views/DataSource.vue'), meta: { title: '数据源管理' } },
      { path: 'sync-tasks', name: 'syncTasks', component: () => import('@/views/sync/SyncTaskList.vue'), meta: { title: '同步任务' } },
      { path: 'execution-monitor', name: 'executionMonitor', component: () => import('@/views/execution/ExecutionMonitor.vue'), meta: { title: '执行监控' } },
      { path: 'sync-monitor', name: 'syncMonitor', component: () => import('@/views/SyncMonitor.vue'), meta: { title: '同步监控' } },

      { path: 'clean-designer', name: 'cleanDesigner', component: () => import('@/views/CleanDesigner.vue'), meta: { title: '数据清洗', roles: ['admin', 'developer'] } },
      { path: 'clean-template-apply', name: 'cleanTemplateApply', component: () => import('@/views/CleanTemplateApply.vue'), meta: { title: '模板应用' } },
      {
        path: 'etl-flows',
        name: 'etlFlows',
        component: () => import('@/views/etl/ETLFlowList.vue'),
        meta: { title: 'ETL 流程' },
      },
      { path: 'etl-flows/:id/design', name: 'etlFlowDesign', component: () => import('@/views/etl/FlowDesigner.vue'), meta: { title: '流程设计器', roles: ['admin', 'developer'] } },
      { path: 'etl-flows/:id/run/:runId', name: 'etlFlowRuntime', component: () => import('@/views/etl/FlowRuntime.vue'), meta: { title: '流程运行', roles: ['admin', 'developer'] } },
      // 流程设计器菜单入口（不直接打开设计器，而是引导用户先选流程）
      { path: 'flow-designer-entry', name: 'flowDesignerEntry', component: () => import('@/views/etl/FlowDesignerEntry.vue'), meta: { title: '流程设计器', roles: ['admin', 'developer'] } },
      // 旧入口兼容：/flow-designer 与 /flow-designer/:id 统一重定向
      { path: 'flow-designer', redirect: '/flow-designer-entry' },
      { path: 'flow-designer/:id', redirect: to => `/etl-flows/${to.params.id}/design` },
      { path: 'resource-quota', name: 'resourceQuota', component: () => import('@/views/resourcequota.vue'), meta: { title: '资源配额', roles: ['admin', 'developer'] } },
      { path: 'report-version', name: 'reportVersion', component: () => import('@/views/ReportVersion.vue'), meta: { title: '报表版本', roles: ['admin', 'developer'] } },
      { path: 'visualization-analysis', name: 'visualizationAnalysis', component: () => import('@/views/VisualizationAnalysis.vue'), meta: { title: '可视化分析', roles: ['admin', 'developer'] } },
      { path: 'collaboration-space', name: 'collaborationSpace', component: () => import('@/views/CollaborationSpace.vue'), meta: { title: '协作空间', roles: ['admin', 'developer'] } },
      { path: 'export-share', name: 'exportShare', component: () => import('@/views/ExportShare.vue'), meta: { title: '导出分享', roles: ['admin', 'developer'] } },
      { path: 'field-lineage', name: 'fieldLineage', component: () => import('@/views/FieldLineage.vue'), meta: { title: '字段血缘' } },
      { path: 'monitor', name: 'monitor', component: () => import('@/views/MonitorDashboard.vue'), meta: { title: '监控面板' } },
      { path: 'alarm', name: 'alarm', component: () => import('@/views/AlarmCenter.vue'), meta: { title: '告警中心' } },
      { path: 'task-schedule', name: 'taskSchedule', component: () => import('@/views/taskschedule.vue'), meta: { title: '任务调度', roles: ['admin', 'developer'] } },

      { path: 'user-permission', name: 'userPermission', component: () => import('@/views/UserPermission.vue'), meta: { title: '用户权限', roles: ['admin'] } },
      { path: 'role-permission', name: 'rolePermission', component: () => import('@/views/RolePermission.vue'), meta: { title: '角色管理', roles: ['admin'] } },
      { path: 'dept-isolation', name: 'departmentProjectIsolation', component: () => import('@/views/DepartmentProjectIsolation.vue'), meta: { title: '部门隔离', roles: ['admin'] } },
      { path: 'access-control', name: 'resourceAccessControl', component: () => import('@/views/ResourceAccessControl.vue'), meta: { title: '资源访问', roles: ['admin'] } },
      { path: 'credential-manager', name: 'credentialManager', component: () => import('@/views/CredentialManager.vue'), meta: { title: '凭证管理', roles: ['admin'] } },
      { path: 'announcement-manage', name: 'announcementManage', component: () => import('@/views/announcement/AnnouncementManage.vue'), meta: { title: '公告管理', roles: ['admin'] } },
      { path: 'audit-logs', name: 'auditLogs', component: () => import('@/views/audit/AuditLogList.vue'), meta: { title: '审计日志', roles: ['admin'] } },
      { path: 'settings', name: 'settings', component: () => import('@/views/SystemSettings.vue'), meta: { title: '系统配置', roles: ['admin'] } },
      { path: 'my-announcements', name: 'myAnnouncements', component: () => import('@/views/announcement/MyAnnouncements.vue'), meta: { title: '我的通知' } },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

function getUserRole() {
  const authRole = localStorage.getItem('auth_role')
  if (authRole) return authRole

  try {
    const user = JSON.parse(localStorage.getItem('current_user'))
    if (user) {
      if (user.is_superuser) return 'admin'
      if (user.is_staff) return 'developer'
      return 'viewer'
    }
  } catch {
  }

  return null
}

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const isLoginPage = to.path === '/login'

  if (!token && !isLoginPage) {
    return next('/login')
  }

  if (token && isLoginPage) {
    return next('/dashboard')
  }

  if (to.meta && to.meta.roles) {
    const role = getUserRole()
    if (!role) {
      return next('/login')
    }
    if (!to.meta.roles.includes(role)) {
      return next('/dashboard')
    }
  }

  next()
})

export default router

export { filterMenuByRole }
