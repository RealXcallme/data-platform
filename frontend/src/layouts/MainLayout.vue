<template>
  <div class="app-container">
    <header class="app-header">
      <div class="header-left">
        <button class="sidebar-toggle" @click="toggleSidebar" aria-label="Toggle sidebar">
          <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <line x1="3" y1="12" x2="21" y2="12" />
            <line x1="3" y1="6" x2="21" y2="6" />
            <line x1="3" y1="18" x2="21" y2="18" />
          </svg>
        </button>
        <div class="logo">
          <div class="logo-icon">
            <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z" />
              <circle cx="12" cy="8" r="3" />
            </svg>
          </div>
          <span class="logo-text">大数据协同管理软件V1.0</span>
        </div>
      </div>

      <nav class="header-center">
        <a
          v-for="item in navItems"
          :key="item.id"
          href="#"
          class="nav-link"
          :class="{ active: currentNav === item.id }"
          @click.prevent="currentNav = item.id"
          :aria-current="currentNav === item.id ? 'page' : undefined"
        >
          {{ item.label }}
        </a>
      </nav>

      <div class="header-right">
        <button class="header-btn" aria-label="Search">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="8" />
            <path d="m21 21-4.35-4.35" />
          </svg>
        </button>

        <button class="header-btn notification-btn" aria-label="Notifications">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
            <path d="m13.73 21 3.77-2.25-3.77-2.25" />
          </svg>
          <span class="notification-badge">3</span>
        </button>

        <div class="user-menu">
          <button class="user-trigger" @click="userMenuOpen = !userMenuOpen" aria-label="User menu">
            <span class="user-name">{{ username }}</span>
            <div class="user-avatar">
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                <circle cx="12" cy="7" r="4" />
              </svg>
            </div>
          </button>
          <Transition name="dropdown">
            <div v-if="userMenuOpen" class="user-dropdown">
              <a href="#" class="dropdown-item" @click.prevent="handleCommand('profile')">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                  <circle cx="12" cy="7" r="4" />
                </svg>
                <span>个人设置</span>
              </a>
              <a href="#" class="dropdown-item" @click.prevent="handleCommand('password')">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
                  <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                </svg>
                <span>修改密码</span>
              </a>
              <hr class="dropdown-divider" />
              <a href="#" class="dropdown-item" @click.prevent="handleCommand('logout')">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                  <polyline points="16 17 21 12 16 7" />
                  <line x1="21" y1="12" x2="9" y2="12" />
                </svg>
                <span>退出登录</span>
              </a>
            </div>
          </Transition>
        </div>
      </div>
    </header>

    <div class="main-content">
      <Transition name="sidebar">
        <aside
          :class="['app-sidebar', { 'sidebar-collapsed': collapsed, 'sidebar-mobile-open': mobileSidebarOpen }]"
          :aria-hidden="collapsed && !mobileSidebarOpen"
        >
          <el-menu
            :default-active="activeMenu"
            :collapse="(collapsed && !mobileSidebarOpen)"
            :collapse-transition="false"
            router
            background-color="#FFFFFF"
            text-color="#6B7280"
            active-text-color="#2563EB"
            class="sidebar-menu"
          >
            <template v-for="section in filteredSidebar" :key="section.title">
              <div class="menu-group-title">{{ section.title }}</div>
              <el-menu-item
                v-for="item in section.items"
                :key="item.id"
                :index="pageToPath[item.route]"
                @click="closeMobileSidebar"
              >
                <el-icon>
                  <component :is="iconMap[item.icon]" />
                </el-icon>
                <template #title>
                  <span class="menu-item-label">{{ item.label }}</span>
                </template>
              </el-menu-item>
            </template>
          </el-menu>
        </aside>
      </Transition>

      <div v-if="mobileSidebarOpen" class="sidebar-backdrop" @click="closeMobileSidebar"></div>

      <main class="page-content">
        <div class="page-header">
          <div class="page-title">
            <h1>{{ currentPageTitle }}</h1>
            <p class="page-description">{{ currentPageDescription }}</p>
          </div>
          <div class="page-actions">
            <slot name="actions"></slot>
          </div>
        </div>

        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {
  DataAnalysis, Coin, Refresh, Lightning, Grid,
  Monitor, OfficeBuilding, MagicStick, TrendCharts, PieChart,
  UserFilled, Operation, Share, Download, Connection,
  Clock, Odometer, Bell, Lock, User, Key, Search, Setting,
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { sidebarSections, pageToPath, pathToPage, filterMenuByRole } from '@/config/menu'
import { clearAuth } from '@/utils/request'
import { hasRole } from '@/utils/permission'

const router = useRouter()
const route = useRoute()

const collapsed = ref(false)
const mobileSidebarOpen = ref(false)
const currentPage = ref('dashboard')
const currentNav = ref('multi-source')
const userMenuOpen = ref(false)
const username = ref(localStorage.getItem('auth_username') || '管理员')

const iconMap = {
  DashboardOutlined: DataAnalysis,
  DatabaseOutlined: Coin,
  SyncOutlined: Refresh,
  ThunderboltOutlined: Lightning,
  ClusterOutlined: Grid,
  Monitor,
  ApartmentOutlined: OfficeBuilding,
  ExperimentOutlined: MagicStick,
  ExportOutlined: Download,
  LineChartOutlined: TrendCharts,
  PieChartOutlined: PieChart,
  TeamOutlined: UserFilled,
  ControlOutlined: Operation,
  NodeIndexOutlined: Share,
  Connection,
  Clock,
  Odometer,
  Bell,
  SafetyOutlined: Lock,
  UserOutlined: User,
  KeyOutlined: Key,
  LockOutlined: Lock,
  NotificationOutlined: Bell,
  FileSearchOutlined: Search,
  SettingOutlined: Setting,
  BellOutlined: Bell,
}

const navItems = [
  { id: 'multi-source', label: '多源数据接入' },
  { id: 'etl', label: 'ETL清洗' },
  { id: 'schedule', label: '任务调度' },
  { id: 'visualization', label: '可视化分析' },
  { id: 'permission', label: '权限管理' },
  { id: 'collaboration', label: '团队协同' },
]

const pageTitles = computed(() => {
  const result = {}
  sidebarSections.forEach(section => {
    section.items.forEach(item => {
      result[item.route] = {
        title: item.label,
        description: '',
      }
    })
  })
  result['dashboard'] = { title: '仪表盘', description: '查看系统整体运行状态、数据接入进展与任务执行概况。' }
  result['datasource'] = { title: '数据源接入', description: '管理所有数据源连接，支持数据库、API、文件与 Kafka。' }
  result['syncMonitor'] = { title: '同步监控', description: '实时监控数据同步任务状态、进度与异常信息。' }
  result['cleanDesigner'] = { title: '清洗设计', description: '管理清洗模板并应用到 ETL 流程。' }
  result['taskSchedule'] = { title: '任务调度', description: '创建与管理 Cron 定时任务，查看执行记录。' }
  result['monitor'] = { title: '监控面板', description: '聚合系统健康、API 流量、调度执行与通知发送。' }
  result['alarm'] = { title: '告警通知', description: '配置通知渠道、测试连通性并管理发送记录。' }
  result['userPermission'] = { title: '用户权限', description: '管理系统用户、角色权限与访问控制。' }
  result['auditLogs'] = { title: '审计日志', description: '查询与追溯系统操作记录。' }
  result['settings'] = { title: '系统设置', description: '全局参数配置与系统偏好设置。' }
  return result
})

const filteredSidebar = computed(() => {
  const role = localStorage.getItem('auth_role')
  if (!role || hasRole('admin')) return sidebarSections
  return filterMenuByRole(role)
})

const activeMenu = computed(() => route.path)

const currentPageTitle = computed(() => {
  const page = pathToPage[route.path]
  const info = pageTitles.value[page]
  return info ? info.title : '大数据协同管理'
})

const currentPageDescription = computed(() => {
  const page = pathToPage[route.path]
  const info = pageTitles.value[page]
  return info ? info.description : ''
})

const toggleSidebar = () => {
  if (window.innerWidth < 992) {
    mobileSidebarOpen.value = !mobileSidebarOpen.value
  } else {
    collapsed.value = !collapsed.value
  }
}

const closeMobileSidebar = () => {
  mobileSidebarOpen.value = false
}

const handleCommand = (command) => {
  userMenuOpen.value = false
  if (command === 'logout') {
    clearAuth()
    localStorage.removeItem('auth_username')
    localStorage.removeItem('auth_role')
    localStorage.removeItem('auth_permissions')
    router.push('/login')
    ElMessage.success('已退出登录')
  } else if (command === 'password') {
    ElMessage.info('修改密码功能')
  } else if (command === 'profile') {
    ElMessage.info('个人设置功能')
  }
}

const handleClickOutside = (event) => {
  if (!event.target.closest('.user-menu')) {
    userMenuOpen.value = false
  }
}

const handleResize = () => {
  if (window.innerWidth >= 992) {
    mobileSidebarOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  window.addEventListener('resize', handleResize)
  const page = pathToPage[route.path]
  if (page) currentPage.value = page
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
  window.removeEventListener('resize', handleResize)
})

watch(() => route.path, (newPath) => {
  currentPage.value = pathToPage[newPath] || 'dashboard'
})
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  background: #F9FAFB;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: linear-gradient(135deg, #1E40AF 0%, #2563EB 50%, #3B82F6 100%);
  color: #FFFFFF;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: 0 4px 20px rgba(30, 64, 175, 0.3);
  position: sticky;
  top: 0;
  z-index: 200;
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.sidebar-toggle {
  background: rgba(255, 255, 255, 0.1);
  border: none;
  border-radius: 8px;
  padding: 8px;
  color: #FFFFFF;
  cursor: pointer;
  transition: background 200ms;
  display: flex;
}

.sidebar-toggle:hover {
  background: rgba(255, 255, 255, 0.2);
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  color: #FFFFFF;
  display: flex;
}

.logo-text {
  font-size: 16px;
  font-weight: 600;
  white-space: nowrap;
}

.header-center {
  display: flex;
  gap: 8px;
}

.nav-link {
  color: rgba(255, 255, 255, 0.85);
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  padding: 8px 16px;
  border-radius: 8px;
  transition: all 200ms;
  position: relative;
  white-space: nowrap;
}

.nav-link:hover {
  color: #FFFFFF;
  background: rgba(255, 255, 255, 0.1);
}

.nav-link.active {
  color: #FFFFFF;
  background: rgba(255, 255, 255, 0.15);
}

.nav-link.active::after {
  content: '';
  position: absolute;
  bottom: -4px;
  left: 50%;
  transform: translateX(-50%);
  width: 20px;
  height: 3px;
  background: #FFFFFF;
  border-radius: 2px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-btn {
  background: rgba(255, 255, 255, 0.1);
  border: none;
  border-radius: 8px;
  padding: 8px;
  color: #FFFFFF;
  cursor: pointer;
  transition: background 200ms;
  position: relative;
  display: flex;
}

.header-btn:hover {
  background: rgba(255, 255, 255, 0.2);
}

.notification-badge {
  position: absolute;
  top: 4px;
  right: 4px;
  min-width: 18px;
  height: 18px;
  background: #EF4444;
  color: #FFFFFF;
  font-size: 11px;
  font-weight: 600;
  border-radius: 9999px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 5px;
}

.user-menu {
  position: relative;
}

.user-trigger {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 4px 16px;
  background: rgba(255, 255, 255, 0.1);
  border: none;
  border-radius: 9999px;
  color: #FFFFFF;
  cursor: pointer;
  transition: background 200ms;
}

.user-trigger:hover {
  background: rgba(255, 255, 255, 0.2);
}

.user-name {
  font-size: 14px;
  font-weight: 500;
}

.user-avatar {
  width: 32px;
  height: 32px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-dropdown {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  background: #FFFFFF;
  border-radius: 12px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  padding: 4px;
  min-width: 180px;
  z-index: 100;
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  color: #374151;
  text-decoration: none;
  border-radius: 8px;
  transition: background 200ms;
}

.dropdown-item:hover {
  background: #F3F4F6;
}

.dropdown-divider {
  border: none;
  border-top: 1px solid #E5E7EB;
  margin: 4px 8px;
}

.main-content {
  display: flex;
  flex: 1;
  min-height: calc(100vh - 56px);
  position: relative;
}

.app-sidebar {
  width: 220px;
  min-width: 220px;
  background: #FFFFFF;
  border-right: 1px solid #E5E7EB;
  padding: 8px 0;
  transition: all 300ms ease;
  overflow-y: auto;
  overflow-x: hidden;
  position: relative;
  z-index: 100;
  display: flex;
  flex-direction: column;
}

.sidebar-collapsed:not(.sidebar-mobile-open) {
  width: 64px;
  min-width: 64px;
}

.sidebar-mobile-open {
  position: fixed;
  left: 0;
  top: 56px;
  bottom: 0;
  width: 220px;
  z-index: 999;
  box-shadow: 4px 0 16px rgba(0, 0, 0, 0.1);
}

.sidebar-menu {
  flex: 1;
  border-right: none !important;
}

.sidebar-menu .menu-group-title {
  font-size: 11px;
  font-weight: 600;
  color: #9CA3AF;
  padding: 16px 20px 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  white-space: nowrap;
  overflow: hidden;
}

.el-menu--collapse .menu-group-title {
  height: 0;
  padding: 0;
  opacity: 0;
  overflow: hidden;
}

.sidebar-menu .el-menu-item {
  height: 44px;
  line-height: 44px;
  margin: 2px 8px;
  border-radius: 8px;
  font-size: 14px;
  color: #6B7280;
}

.sidebar-menu .el-menu-item:hover {
  background-color: #EFF6FF !important;
  color: #2563EB !important;
}

.sidebar-menu .el-menu-item.is-active {
  background-color: #EFF6FF !important;
  color: #2563EB !important;
}

.sidebar-menu .el-menu-item .el-icon {
  font-size: 18px;
}

.menu-item-label {
  margin-left: 4px;
}

.sidebar-collapsed:not(.sidebar-mobile-open) .menu-group-title,
.sidebar-collapsed:not(.sidebar-mobile-open) .menu-item-label {
  display: none;
}

.sidebar-backdrop {
  position: fixed;
  top: 56px;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 998;
}

.page-content {
  flex: 1;
  padding: 12px 16px;
  overflow-y: auto;
  background: #F5F7FA;
  max-width: 1600px;
  margin: 0 auto;
  width: 100%;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.page-title h1 {
  font-size: 16px;
  font-weight: 600;
  color: #1F2937;
  margin: 0;
}

.page-description {
  font-size: 12px;
  color: #6B7280;
  margin: 0;
}

.page-actions {
  display: flex;
  gap: 12px;
  flex-shrink: 0;
}

.sidebar-enter-active,
.sidebar-leave-active {
  transition: transform 300ms ease;
}

.sidebar-enter-from,
.sidebar-leave-to {
  transform: translateX(-100%);
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: all 200ms ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

.page-enter-active,
.page-leave-active {
  transition: all 300ms ease;
}

.page-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.page-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}

@media (max-width: 1200px) {
  .header-center {
    gap: 4px;
  }

  .nav-link {
    padding: 6px 12px;
    font-size: 13px;
  }
}

@media (max-width: 992px) {
  .header-center {
    display: none;
  }

  .logo-text {
    display: none;
  }

  .app-sidebar {
    transform: translateX(-100%);
    position: fixed;
    left: 0;
    top: 56px;
    bottom: 0;  /* mobile-sidebar top fixed */
  }

  .sidebar-mobile-open {
    transform: translateX(0);
  }

  .page-header {
    flex-direction: column;
    gap: 16px;
  }

  .page-actions {
    flex-wrap: wrap;
  }
}

@media (max-width: 576px) {
  .user-name {
    display: none;
  }

  .page-content {
    padding: 16px;
  }

  .page-title h1 {
    font-size: 24px;
  }

  .header-right {
    gap: 8px;
  }
}
</style>
