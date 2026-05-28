export const sidebarSections = [
  {
    title: '概览',
    items: [
      { id: 'dashboard', label: '数据看板', route: 'dashboard', icon: 'DashboardOutlined' },
    ],
  },
  {
    title: '数据接入',
    items: [
      { id: 'datasource', label: '数据源管理', route: 'datasource', icon: 'DatabaseOutlined' },
      { id: 'syncMonitor', label: '同步监控', route: 'syncMonitor', icon: 'SyncOutlined' },
      { id: 'cleanTemplateApply', label: '模板应用', route: 'cleanTemplateApply', icon: 'ThunderboltOutlined' },
      { id: 'syncTasks', label: '同步任务', route: 'syncTasks', icon: 'ClusterOutlined' },
      { id: 'executionMonitor', label: '执行监控', route: 'executionMonitor', icon: 'Monitor' },
    ],
  },
  {
    title: '数据治理',
    items: [
      { id: 'etlFlows', label: 'ETL 流程', route: 'etlFlows', icon: 'Connection' },
      { id: 'flowDesignerEntry', label: '流程设计器', route: 'flowDesignerEntry', icon: 'ApartmentOutlined', roles: ['admin', 'developer'] },
      { id: 'cleanDesigner', label: '数据清洗', route: 'cleanDesigner', icon: 'ExperimentOutlined', roles: ['admin', 'developer'] },
      { id: 'resourceQuota', label: '资源配额', route: 'resourceQuota', icon: 'DashboardOutlined', roles: ['admin', 'developer'] },
      { id: 'reportVersion', label: '报表版本', route: 'reportVersion', icon: 'LineChartOutlined', roles: ['admin', 'developer'] },
      { id: 'visualizationAnalysis', label: '可视化分析', route: 'visualizationAnalysis', icon: 'PieChartOutlined', roles: ['admin', 'developer'] },
      { id: 'collaborationSpace', label: '协作空间', route: 'collaborationSpace', icon: 'TeamOutlined', roles: ['admin', 'developer'] },
      { id: 'exportShare', label: '导出分享', route: 'exportShare', icon: 'ExportOutlined', roles: ['admin', 'developer'] },
    ],
  },
  {
    title: '数据质量',
    items: [
      { id: 'monitor', label: '监控面板', route: 'monitor', icon: 'ControlOutlined' },
      { id: 'fieldLineage', label: '字段血缘', route: 'fieldLineage', icon: 'NodeIndexOutlined' },
    ],
  },
  {
    title: '管理',
    items: [
      { id: 'taskSchedule', label: '任务调度', route: 'taskSchedule', icon: 'Clock', roles: ['admin', 'developer'] },
      { id: 'alarm', label: '告警通知', route: 'alarm', icon: 'Bell' },
    ],
  },
  {
    title: '系统设置',
    items: [
      { id: 'userPermission', label: '用户权限', route: 'userPermission', icon: 'SafetyOutlined', roles: ['admin'] },
      { id: 'rolePermission', label: '角色管理', route: 'rolePermission', icon: 'UserOutlined', roles: ['admin'] },
      { id: 'departmentProjectIsolation', label: '部门隔离', route: 'departmentProjectIsolation', icon: 'ApartmentOutlined', roles: ['admin'] },
      { id: 'resourceAccessControl', label: '资源访问', route: 'resourceAccessControl', icon: 'KeyOutlined', roles: ['admin'] },
      { id: 'credentialManager', label: '凭证管理', route: 'credentialManager', icon: 'LockOutlined', roles: ['admin'] },
      { id: 'announcementManage', label: '公告管理', route: 'announcementManage', icon: 'NotificationOutlined', roles: ['admin'] },
      { id: 'auditLogs', label: '审计日志', route: 'auditLogs', icon: 'FileSearchOutlined', roles: ['admin'] },
      { id: 'settings', label: '系统配置', route: 'settings', icon: 'SettingOutlined', roles: ['admin'] },
    ],
  },
  {
    title: '我的',
    items: [
      { id: 'myAnnouncements', label: '我的通知', route: 'myAnnouncements', icon: 'BellOutlined' },
    ],
  },
]

export function filterMenuByRole(role) {
  if (!role) return sidebarSections
  return sidebarSections.map(section => ({
    ...section,
    items: section.items.filter(item => {
      if (!item.roles) return true
      return item.roles.includes(role)
    })
  })).filter(section => section.items.length > 0)
}

export const pageToPath = {
  dashboard:                    '/dashboard',
  datasource:                   '/datasource',
  syncMonitor:                  '/sync-monitor',
  cleanDesigner:                '/clean-designer',
  syncTasks:                    '/sync-tasks',
  executionMonitor:             '/execution-monitor',
  credentialManager:            '/credential-manager',
  userPermission:               '/user-permission',
  rolePermission:               '/role-permission',
  departmentProjectIsolation:   '/dept-isolation',
  resourceAccessControl:        '/access-control',
  announcementManage:           '/announcement-manage',
  auditLogs:                    '/audit-logs',
  settings:                     '/settings',
  taskSchedule:                 '/task-schedule',
  cleanTemplateApply:           '/clean-template-apply',
  fieldLineage:                 '/field-lineage',
  resourceQuota:                '/resource-quota',
  reportVersion:                '/report-version',
  visualizationAnalysis:        '/visualization-analysis',
  collaborationSpace:           '/collaboration-space',
  exportShare:                  '/export-share',
  monitor:                      '/monitor',
  alarm:                        '/alarm',
  flowDesignerEntry:            '/flow-designer-entry',
  etlFlows:                     '/etl-flows',
  myAnnouncements:              '/my-announcements',
}

export const pathToPage = {
  '/dashboard':                       'dashboard',
  '/datasource':                      'datasource',
  '/sync-monitor':                    'syncMonitor',
  '/clean-designer':                  'cleanDesigner',
  '/sync-tasks':                      'syncTasks',
  '/execution-monitor':              'executionMonitor',
  '/credential-manager':              'credentialManager',
  '/user-permission':                 'userPermission',
  '/role-permission':                 'rolePermission',
  '/dept-isolation':                 'departmentProjectIsolation',
  '/access-control':                 'resourceAccessControl',
  '/announcement-manage':             'announcementManage',
  '/audit-logs':                      'auditLogs',
  '/settings':                        'settings',
  '/task-schedule':                   'taskSchedule',
  '/clean-template-apply':            'cleanTemplateApply',
  '/field-lineage':                   'fieldLineage',
  '/resource-quota':                  'resourceQuota',
  '/report-version':                  'reportVersion',
  '/visualization-analysis':          'visualizationAnalysis',
  '/collaboration-space':             'collaborationSpace',
  '/export-share':                    'exportShare',
  '/monitor':                         'monitor',
  '/alarm':                           'alarm',
  '/etl-flows':                       'etlFlows',
  '/flow-designer-entry':             'flowDesignerEntry',
  '/my-announcements':                'myAnnouncements',
}
