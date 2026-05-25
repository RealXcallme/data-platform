// 侧边栏菜单配置 —— 统一管理 sidebar / pageTitle / route mapping
// 新增页面只需在此文件加一个 entry
import { PERMISSIONS } from '@/constants/permissions'

export const sidebarSections = [
  {
    title: '核心功能',
    items: [
      { id: 'dashboard', label: '仪表盘', route: 'dashboard', icon: 'M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9z' },
      { id: 'datasources', label: '数据源管理', route: 'datasources', icon: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z', permissions: [PERMISSIONS.DATASOURCE_VIEW] },
      { id: 'syncTasks', label: '同步任务', route: 'syncTasks', icon: 'M13 2L3 14h9l-1 8 10-12h-9l1-8z', permissions: [PERMISSIONS.SYNC_VIEW] },
      { id: 'syncMonitor', label: '同步监控', route: 'syncMonitor', icon: 'M13 2L3 14h9l-1 8 10-12h-9l1-8z' },
      { id: 'etlFlows', label: 'ETL 流程', route: 'etlFlows', icon: 'M12 20V10', permissions: [PERMISSIONS.ETL_VIEW] },
      { id: 'cleanFlow', label: '清洗流程', route: 'cleanFlow', icon: 'M12 20V10' },
      { id: 'cleanDesign', label: '清洗设计', route: 'cleanDesign', icon: 'M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z' },
      { id: 'fieldLineage', label: '字段血缘', route: 'fieldLineage', icon: 'M18 20V10' }
    ]
  },
  {
    title: '管理',
    items: [
      { id: 'executions', label: '执行监控', route: 'executions', icon: 'M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0z', permissions: [PERMISSIONS.EXECUTION_VIEW] },
      { id: 'taskSchedule', label: '任务调度', route: 'taskSchedule', icon: 'M12 8v4l3 3' },
      { id: 'cronTask', label: 'Cron任务', route: 'cronTask', icon: 'M12 8v4l3 3' },
      { id: 'monitorPanel', label: '监控面板', route: 'monitorPanel', icon: 'M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0z' },
      { id: 'resourceQuota', label: '资源配额', route: 'resourceQuota', icon: 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2' },
      { id: 'alarmNotification', label: '告警通知', route: 'alarmNotification', icon: 'M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9' }
    ]
  },
  {
    title: '可视化',
    items: [
      { id: 'dashboards', label: '分析看板', route: 'dashboards', icon: 'M15 3h6v6h-6V3zM9 3h6v6H9V3zM3 9h6v6H3V9zm18 6h3v3h-3v-3zm-21 0h3v3H3v-3zm18-12h3v3h-3V3zm-21 0h3v3H3V3z', permissions: [PERMISSIONS.DASHBOARD_VIEW] },
      { id: 'visualization', label: '可视化分析', route: 'visualization', icon: 'M15 3h6v6h-6V3zM9 3h6v6H9V3zM3 9h6v6H3V9zm18 6h3v3h-3v-3zm-21 0h3v3H3v-3zm18-12h3v3h-3V3zm-21 0h3v3H3V3z' },
      { id: 'dataSourceBinding', label: '数据源绑定', route: 'dataSourceBinding', icon: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z' },
      { id: 'dynamicDrilldown', label: '动态下钻', route: 'dynamicDrilldown', icon: 'M12 20V10' },
      { id: 'cacheStrategy', label: '缓存策略', route: 'cacheStrategy', icon: 'M15 3h6v6h-6V3zM9 3h6v6H9V3zM3 9h6v6H3V9z' },
      { id: 'exportShare', label: '导出分享', route: 'exportShare', icon: 'M12 10v6' }
    ]
  },
  {
    title: '权限',
    items: [
      { id: 'rolePermission', label: '角色权限', route: 'rolePermission', icon: 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2' },
      { id: 'userPermission', label: '用户权限', route: 'userPermission', icon: 'M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2' },
      { id: 'resourceAccess', label: '资源访问', route: 'resourceAccess', icon: 'M12 12h8v4H4v-4h8z' },
      { id: 'ssoConfig', label: 'SSO配置', route: 'ssoConfig', icon: 'M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2' }
    ]
  },
  {
    title: '系统',
    items: [
      { id: 'credential', label: '凭证管理', route: 'credential', icon: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z' },
      { id: 'auditLogs', label: '审计日志', route: 'auditLogs', icon: 'M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z', permissions: [PERMISSIONS.AUDIT_VIEW] },
      { id: 'settings', label: '系统设置', route: 'settings', icon: 'M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z' }
    ]
  },
  {
    title: '团队协同',
    items: [
      { id: 'workspaces', label: '团队协同', route: 'workspaces', icon: 'M20 13V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v7m16 0v5a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-5m16 0h-2.586a1 1 0 0 0-.707.293l-2.414 2.414a1 1 0 0 1-.707.293h-3.172a1 1 0 0 1-.707-.293l-2.414-2.414A1 1 0 0 0 6.586 13H4', permissions: [PERMISSIONS.WORKSPACE_VIEW] },
      { id: 'collaborationSpace', label: '协作空间公告', route: 'collaborationSpace', icon: 'M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0z' },
      { id: 'discussion', label: '讨论区', route: 'discussion', icon: 'M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-5l-5 5v-5z' },
      { id: 'datasetShare', label: '数据共享', route: 'datasetShare', icon: 'M13.828 10.172a4 4 0 0 0-5.656 0l-4 4a4 4 0 1 0 5.656 5.656l1.102-1.101m-.758-4.899a4 4 0 0 0 5.656 0l4-4a4 4 0 0 0-5.656-5.656l-1.1 1.1' },
      { id: 'commentMention', label: '评论@提及', route: 'commentMention', icon: 'M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-5l-5 5v-5z' },
      { id: 'taskAssignment', label: '任务分配', route: 'taskAssignment', icon: 'M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2M9 5a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2' },
      { id: 'reportVersion', label: '版本管理', route: 'reportVersion', icon: 'M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z' }
    ]
  }
]

export const pageTitles = {
  dashboard: { title: '仪表盘', description: '系统概览与关键指标' },
  datasources: { title: '数据源管理', description: '管理所有数据源连接配置' },
  syncTasks: { title: '同步任务', description: '配置和管理数据同步任务' },
  executions: { title: '执行监控', description: '查看同步任务执行记录和统计' },
  etlFlows: { title: 'ETL 流程', description: '可视化数据清洗流程设计' },
  dashboards: { title: '分析看板', description: '创建和管理数据分析看板' },
  dashboardDetail: { title: '看板详情', description: '查看和编辑分析看板' },
  workspaces: { title: '团队协同', description: '团队工作空间与协作' },
  workspaceDetail: { title: '工作空间', description: '管理空间成员和资源' },
  auditLogs: { title: '审计日志', description: '查看系统操作审计记录' },
  etlFlowDesign: { title: '流程设计器', description: '拖拽设计 ETL 流程' },
  dataSourceHealth: { title: '数据源健康检查', description: '监控和管理所有数据源状态' },
  syncMonitor: { title: '同步监控', description: '实时监控数据同步状态' },
  cleanFlow: { title: '清洗流程设计', description: '设计和管理ETL清洗流程' },
  cleanDesign: { title: '清洗设计', description: '配置数据清洗规则' },
  fieldLineage: { title: '字段血缘分析', description: '追踪数据血缘关系' },
  taskSchedule: { title: '任务调度', description: '管理和调度数据任务' },
  cronTask: { title: 'Cron定时任务', description: '创建和管理定时任务' },
  monitorPanel: { title: '监控面板', description: '实时运行监控' },
  resourceQuota: { title: '资源配额', description: '管理资源分配和隔离' },
  alarmNotification: { title: '告警通知', description: '配置告警规则和通知' },
  visualization: { title: '可视化分析', description: '创建和管理可视化图表' },
  dataSourceBinding: { title: '数据源绑定', description: '绑定数据源到图表' },
  dynamicDrilldown: { title: '动态下钻', description: '配置数据下钻联动' },
  cacheStrategy: { title: '缓存策略', description: '配置缓存和刷新策略' },
  exportShare: { title: '导出分享', description: '导出和分享报表' },
  rolePermission: { title: '角色权限', description: '管理角色和权限矩阵' },
  userPermission: { title: '用户权限', description: '管理用户权限' },
  resourceAccess: { title: '资源访问控制', description: '配置资源级访问控制' },
  ssoConfig: { title: 'SSO配置', description: '配置单点登录' },
  credential: { title: '凭证管理', description: '管理安全凭证' },
  auditLog: { title: '审计日志', description: '查看操作审计日志' },
  settings: { title: '系统设置', description: '配置系统参数' },
  workspace: { title: '工作空间', description: '团队工作空间' },
  collaborationSpace: { title: '协作空间公告', description: '发布和管理团队公告' },
  discussion: { title: '讨论区', description: '团队讨论和交流' },
  datasetShare: { title: '数据集共享', description: '共享数据集和权限' },
  commentMention: { title: '评论@提及', description: '评论和@提及功能' },
  taskAssignment: { title: '任务分配', description: '分配和跟踪任务' },
  reportVersion: { title: '版本管理', description: '管理报表版本' }
}

// menuId → URL path（用于 navigateTo）
export const pageToPath = {
  dashboard: '/dashboard',
  datasources: '/datasources',
  syncTasks: '/sync-tasks',
  executions: '/executions',
  etlFlows: '/etl-flows',
  dashboards: '/dashboards',
  workspaces: '/workspaces',
  auditLogs: '/audit-logs',
  dataSourceHealth: '/',
  credential: '/credential',
  cleanFlow: '/clean-flow',
  cleanDesign: '/clean-design',
  fieldLineage: '/field-lineage',
  cronTask: '/cron-task',
  taskSchedule: '/task-schedule',
  resourceQuota: '/resource-quota',
  monitorPanel: '/monitor-panel',
  alarmNotification: '/alarm-notification',
  visualization: '/visualization',
  dataSourceBinding: '/data-source-binding',
  dynamicDrilldown: '/dynamic-drilldown',
  cacheStrategy: '/cache-strategy',
  exportShare: '/export-share',
  rolePermission: '/role-permission',
  userPermission: '/user-permission',
  resourceAccess: '/resource-access',
  ssoConfig: '/sso-config',
  auditLog: '/audit-log',
  syncMonitor: '/sync-monitor',
  settings: '/settings',
  workspace: '/workspace',
  collaborationSpace: '/collaboration-space',
  discussion: '/discussion',
  datasetShare: '/dataset-share',
  commentMention: '/comment-mention',
  taskAssignment: '/task-assignment',
  reportVersion: '/report-version',
}

// URL path → menuId（用于 watch route.path）
export const pathToPage = {
  '/': 'dataSourceHealth',
  '/dashboard': 'dashboard',
  '/datasources': 'datasources',
  '/sync-tasks': 'syncTasks',
  '/executions': 'executions',
  '/credential': 'credential',
  '/clean-flow': 'cleanFlow',
  '/clean-design': 'cleanDesign',
  '/field-lineage': 'fieldLineage',
  '/cron-task': 'cronTask',
  '/task-schedule': 'taskSchedule',
  '/resource-quota': 'resourceQuota',
  '/monitor-panel': 'monitorPanel',
  '/alarm-notification': 'alarmNotification',
  '/visualization': 'visualization',
  '/data-source-binding': 'dataSourceBinding',
  '/dynamic-drilldown': 'dynamicDrilldown',
  '/cache-strategy': 'cacheStrategy',
  '/export-share': 'exportShare',
  '/role-permission': 'rolePermission',
  '/user-permission': 'userPermission',
  '/resource-access': 'resourceAccess',
  '/sso-config': 'ssoConfig',
  '/audit-log': 'auditLog',
  '/sync-monitor': 'syncMonitor',
  '/settings': 'settings',
  '/workspace': 'workspace',
  '/collaboration-space': 'collaborationSpace',
  '/discussion': 'discussion',
  '/dataset-share': 'datasetShare',
  '/comment-mention': 'commentMention',
  '/task-assignment': 'taskAssignment',
  '/report-version': 'reportVersion',
  '/dashboards': 'dashboards',
  '/workspaces': 'workspaces',
  '/audit-logs': 'auditLogs',
  '/etl-flows': 'etlFlows',
  '/sync-tasks': 'syncTasks',
  '/executions': 'executions',
}
