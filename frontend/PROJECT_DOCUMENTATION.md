# 大数据协同管理软件前端项目文档

---

## 一、项目目录结构

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   ├── admin/
│   │   │   ├── AnnouncementManagement.vue
│   │   │   ├── AuditLogViewer.vue
│   │   │   └── CredentialManagement.vue
│   │   ├── analysis/
│   │   │   ├── InteractiveAnalysis.vue
│   │   │   ├── LineageAnalyzer.vue
│   │   │   └── VisualizationBuilder.vue
│   │   ├── collaboration/
│   │   │   ├── CommentSystem.vue
│   │   │   └── SharingPanel.vue
│   │   ├── common/
│   │   │   ├── Button.vue
│   │   │   ├── Button.spec.js
│   │   │   ├── Card.vue
│   │   │   ├── Card.spec.js
│   │   │   ├── Input.vue
│   │   │   ├── Input.spec.js
│   │   │   ├── Select.vue
│   │   │   ├── Select.spec.js
│   │   │   ├── Modal.vue
│   │   │   ├── Toast.vue
│   │   │   ├── Loading.vue
│   │   │   ├── ResponsiveLayout.vue
│   │   │   └── ThemeSwitcher.vue
│   │   ├── data/
│   │   │   ├── DataExportDialog.vue
│   │   │   ├── DataQualityDashboard.vue
│   │   │   ├── DataSourceWizard.vue
│   │   │   ├── DimensionHierarchy.vue
│   │   │   ├── ImportExportWizard.vue
│   │   │   ├── MetricConfiguration.vue
│   │   │   └── VersionComparison.vue
│   │   ├── etl/
│   │   │   ├── DependencyOrchestrator.vue
│   │   │   ├── ETLFlowDesigner.vue
│   │   │   └── FlowNodeLibrary.vue
│   │   ├── monitoring/
│   │   │   ├── HealthChecker.vue
│   │   │   ├── PerformanceMonitor.vue
│   │   │   └── SyncMonitor.vue
│   │   ├── notification/
│   │   │   ├── AlertCenter.vue
│   │   │   ├── NotificationList.vue
│   │   │   └── RealtimeAlert.vue
│   │   ├── schedule/
│   │   │   ├── CronTaskCreator.vue
│   │   │   ├── SyncTaskConfig.vue
│   │   │   └── TaskBoard.vue
│   │   └── security/
│   │       ├── DepartmentManager.vue
│   │       ├── ResourceAccess.vue
│   │       └── SSOConfiguration.vue
│   ├── config/
│   │   └── index.js
│   ├── layouts/
│   │   └── MainLayout.vue
│   ├── router/
│   │   └── index.js
│   ├── services/
│   │   ├── api.js
│   │   ├── index.js
│   │   ├── AnnouncementService.js
│   │   ├── AuditService.js
│   │   ├── AuthorizationService.js
│   │   ├── BatchService.js
│   │   ├── CommentService.js
│   │   ├── CredentialService.js
│   │   ├── DataBindingService.js
│   │   ├── DebuggerService.js
│   │   ├── ExecutionService.js
│   │   ├── ExportService.js
│   │   ├── FilterService.js
│   │   ├── HierarchyService.js
│   │   ├── IsolationService.js
│   │   ├── LineageService.js
│   │   ├── MonitoringService.js
│   │   ├── NotificationService.js
│   │   ├── OrchestrationService.js
│   │   ├── PerformanceService.js
│   │   ├── PermissionService.js
│   │   ├── PreviewService.js
│   │   ├── QualityService.js
│   │   ├── ScheduleService.js
│   │   ├── SharingService.js
│   │   ├── SSOService.js
│   │   ├── TaskService.js
│   │   ├── TemplateService.js
│   │   └── VersionService.js
│   ├── stores/
│   │   └── app.js
│   ├── styles/
│   │   ├── app.scss
│   │   ├── global.css
│   │   ├── global.scss
│   │   ├── theme.scss
│   │   ├── variables.css
│   │   └── variables.scss
│   ├── utils/
│   │   ├── api.js
│   │   ├── DataSourceManager.js
│   │   ├── index.js
│   │   ├── request.js
│   │   └── utils.spec.js
│   ├── views/
│   │   ├── AlarmNotification.vue
│   │   ├── AnnouncementView.vue
│   │   ├── AuditLog.vue
│   │   ├── AuditView.vue
│   │   ├── CacheStrategy.vue
│   │   ├── CleanDesign.vue
│   │   ├── CleanFlowDesign.vue
│   │   ├── CleanTemplateApply.vue
│   │   ├── CollaborationSpace.vue
│   │   ├── CommentMention.vue
│   │   ├── CredentialManagement.vue
│   │   ├── CronTaskCreate.vue
│   │   ├── DatasetShare.vue
│   │   ├── DataSourceBinding.vue
│   │   ├── DataSourceHealth.vue
│   │   ├── DynamicDrilldown.vue
│   │   ├── ExecutionView.vue
│   │   ├── ExportShare.vue
│   │   ├── FieldLineage.vue
│   │   ├── HomeView.vue
│   │   ├── MonitorPanel.vue
│   │   ├── OrchestrationView.vue
│   │   ├── PermissionView.vue
│   │   ├── PlaceholderView.vue
│   │   ├── ReportVersion.vue
│   │   ├── ResourceAccessControl.vue
│   │   ├── ResourceQuota.vue
│   │   ├── RolePermission.vue
│   │   ├── SSOConfig.vue
│   │   ├── TaskAssignment.vue
│   │   ├── TaskSchedule.vue
│   │   ├── UserPermission.vue
│   │   └── VisualizationAnalysis.vue
│   ├── App.vue
│   └── main.js
├── package.json
├── vitest.config.js
└── vue.config.js
```

---

## 二、package.json

```json
{
  "name": "data-platform-frontend",
  "version": "1.0.0",
  "description": "Data Management Platform Frontend",
  "main": "src/main.js",
  "scripts": {
    "dev": "vue-cli-service serve",
    "build": "vue-cli-service build",
    "lint": "vue-cli-service lint",
    "test": "vitest run",
    "test:watch": "vitest"
  },
  "dependencies": {
    "axios": "^1.16.1",
    "copy-webpack-plugin": "^14.0.0",
    "css-minimizer-webpack-plugin": "^8.0.0",
    "element-plus": "^2.5.0",
    "pinia": "^2.1.0",
    "vue": "^3.4.0",
    "vue-flow": "^0.3.0",
    "vue-router": "^4.6.4",
    "webpack-dev-server": "^5.2.4"
  },
  "devDependencies": {
    "@vue/cli-service": "^5.0.9",
    "@vue/compiler-sfc": "^3.4.0",
    "@vitejs/plugin-vue": "^5.2.1",
    "@vue/test-utils": "^2.4.6",
    "jsdom": "^25.0.1",
    "sass": "^1.100.0",
    "sass-loader": "^17.0.0",
    "vitest": "^2.1.8"
  },
  "overrides": {
    "postcss": "8.4.47",
    "serialize-javascript": "6.0.2",
    "uuid": "11.1.1"
  },
  "keywords": [
    "data-management",
    "vue",
    "frontend"
  ],
  "author": "",
  "license": "MIT"
}
```

---

## 三、路由配置 (src/router/index.js)

```javascript
import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '@/layouts/MainLayout.vue'

const routes = [
  {
    path: '/',
    component: MainLayout,
    children: [
      {
        path: '',
        name: 'dataSourceHealth',
        component: () => import(/* webpackChunkName: "data-source" */ '@/views/DataSourceHealth.vue'),
        meta: { title: '数据源健康检查' }
      },
      {
        path: '/dashboard',
        name: 'dashboard',
        component: () => import(/* webpackChunkName: "dashboard" */ '@/views/HomeView.vue'),
        meta: { title: '仪表盘' }
      },
      {
        path: '/credential',
        name: 'credential',
        component: () => import(/* webpackChunkName: "security" */ '@/views/CredentialManagement.vue'),
        meta: { title: '连接凭证安全管理' }
      },
      {
        path: '/clean-flow',
        name: 'cleanFlow',
        component: () => import(/* webpackChunkName: "etl" */ '@/views/CleanFlowDesign.vue'),
        meta: { title: '清洗流程设计' }
      },
      {
        path: '/clean-template',
        name: 'cleanTemplate',
        component: () => import(/* webpackChunkName: "etl" */ '@/views/CleanTemplateApply.vue'),
        meta: { title: '清洗模板快速应用' }
      },
      {
        path: '/clean-design',
        name: 'cleanDesign',
        component: () => import(/* webpackChunkName: "etl" */ '@/views/CleanDesign.vue'),
        meta: { title: '清洗设计' }
      },
      {
        path: '/field-lineage',
        name: 'fieldLineage',
        component: () => import(/* webpackChunkName: "analysis" */ '@/views/FieldLineage.vue'),
        meta: { title: '字段血缘与影响分析' }
      },
      {
        path: '/cron-task',
        name: 'cronTask',
        component: () => import(/* webpackChunkName: "schedule" */ '@/views/CronTaskCreate.vue'),
        meta: { title: 'Cron定时任务创建' }
      },
      {
        path: '/task-schedule',
        name: 'taskSchedule',
        component: () => import(/* webpackChunkName: "schedule" */ '@/views/TaskSchedule.vue'),
        meta: { title: '任务调度' }
      },
      {
        path: '/resource-quota',
        name: 'resourceQuota',
        component: () => import(/* webpackChunkName: "system" */ '@/views/ResourceQuota.vue'),
        meta: { title: '资源配额与隔离' }
      },
      {
        path: '/monitor-panel',
        name: 'monitorPanel',
        component: () => import(/* webpackChunkName: "monitor" */ '@/views/MonitorPanel.vue'),
        meta: { title: '实时运行监控面板' }
      },
      {
        path: '/alarm-notification',
        name: 'alarmNotification',
        component: () => import(/* webpackChunkName: "monitor" */ '@/views/AlarmNotification.vue'),
        meta: { title: '告警通知集成配置' }
      },
      {
        path: '/visualization',
        name: 'visualization',
        component: () => import(/* webpackChunkName: "visualization" */ '@/views/VisualizationAnalysis.vue'),
        meta: { title: '可视化分析' }
      },
      {
        path: '/data-source-binding',
        name: 'dataSourceBinding',
        component: () => import(/* webpackChunkName: "visualization" */ '@/views/DataSourceBinding.vue'),
        meta: { title: '数据源绑定与联合' }
      },
      {
        path: '/dynamic-drilldown',
        name: 'dynamicDrilldown',
        component: () => import(/* webpackChunkName: "visualization" */ '@/views/DynamicDrilldown.vue'),
        meta: { title: '动态下钻与联动' }
      },
      {
        path: '/cache-strategy',
        name: 'cacheStrategy',
        component: () => import(/* webpackChunkName: "visualization" */ '@/views/CacheStrategy.vue'),
        meta: { title: '实时刷新与缓存策略' }
      },
      {
        path: '/export-share',
        name: 'exportShare',
        component: () => import(/* webpackChunkName: "visualization" */ '@/views/ExportShare.vue'),
        meta: { title: '导出与分享控制' }
      },
      {
        path: '/role-permission',
        name: 'rolePermission',
        component: () => import(/* webpackChunkName: "security" */ '@/views/RolePermission.vue'),
        meta: { title: '角色与权限矩阵' }
      },
      {
        path: '/user-permission',
        name: 'userPermission',
        component: () => import(/* webpackChunkName: "security" */ '@/views/UserPermission.vue'),
        meta: { title: '用户权限' }
      },
      {
        path: '/resource-access',
        name: 'resourceAccess',
        component: () => import(/* webpackChunkName: "security" */ '@/views/ResourceAccessControl.vue'),
        meta: { title: '资源级访问控制' }
      },
      {
        path: '/sso-config',
        name: 'ssoConfig',
        component: () => import(/* webpackChunkName: "security" */ '@/views/SSOConfig.vue'),
        meta: { title: '身份与单点登录配置' }
      },
      {
        path: '/audit-log',
        name: 'auditLog',
        component: () => import(/* webpackChunkName: "system" */ '@/views/AuditLog.vue'),
        meta: { title: '操作日志审计报表' }
      },
      {
        path: '/dataset-share',
        name: 'datasetShare',
        component: () => import(/* webpackChunkName: "collaboration" */ '@/views/DatasetShare.vue'),
        meta: { title: '数据集共享与权限' }
      },
      {
        path: '/comment-mention',
        name: 'commentMention',
        component: () => import(/* webpackChunkName: "collaboration" */ '@/views/CommentMention.vue'),
        meta: { title: '评论与@提及机制' }
      },
      {
        path: '/task-assignment',
        name: 'taskAssignment',
        component: () => import(/* webpackChunkName: "collaboration" */ '@/views/TaskAssignment.vue'),
        meta: { title: '任务分配与跟踪' }
      },
      {
        path: '/report-version',
        name: 'reportVersion',
        component: () => import(/* webpackChunkName: "collaboration" */ '@/views/ReportVersion.vue'),
        meta: { title: '报告版本管理' }
      },
      {
        path: '/collaboration-space',
        name: 'collaborationSpace',
        component: () => import(/* webpackChunkName: "collaboration" */ '@/views/CollaborationSpace.vue'),
        meta: { title: '协作空间公告' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0, behavior: 'smooth' }
    }
  }
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 大数据协同管理软件` : '大数据协同管理软件'
  next()
})

export default router
```

---

## 四、项目关键信息

### 技术栈
- **框架**: Vue 3 (Composition API)
- **路由**: Vue Router 4
- **状态管理**: Pinia
- **构建工具**: Vue CLI 5
- **测试框架**: Vitest
- **样式**: SCSS/Sass

### 核心功能模块
1. **数据源管理**: 健康检查、绑定配置
2. **ETL流程**: 清洗流程设计、模板应用
3. **数据分析**: 字段血缘、可视化分析、动态下钻
4. **任务调度**: Cron定时任务、任务分配
5. **系统监控**: 实时监控面板、告警通知
6. **安全管理**: 角色权限、SSO配置、审计日志
7. **协作功能**: 数据集共享、评论提及、版本管理

### 性能优化
- 路由懒加载 (webpackChunkName)
- 代码分割
- 组件按需加载

---

**文档生成时间**: 2026-05-25