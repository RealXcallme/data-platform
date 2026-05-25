<template>
  <div class="app-container">
    <header class="app-header">
      <div class="header-left">
        <button 
          class="sidebar-toggle" 
          @click="toggleSidebar"
          aria-label="Toggle sidebar"
        >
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
          :href="item.href"
          class="nav-link"
          :class="{ active: currentNav === item.id }"
          @click.prevent="currentNav = item.id"
          :aria-current="currentNav === item.id ? 'page' : undefined"
        >
          {{ item.label }}
        </a>
      </nav>
      
      <div class="header-right">
        <button class="header-btn notification-btn" aria-label="Notifications">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
            <path d="m13.73 21 3.77-2.25-3.77-2.25" />
          </svg>
          <span class="notification-badge">3</span>
        </button>
        <button class="header-btn search-btn" aria-label="Search">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="8" />
            <path d="m21 21-4.35-4.35" />
          </svg>
        </button>
        <div class="user-menu">
          <button class="user-trigger" aria-label="User menu">
            <span class="user-name">管理员</span>
            <div class="user-avatar">
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                <circle cx="12" cy="7" r="4" />
              </svg>
            </div>
          </button>
          <Transition name="dropdown">
            <div v-if="userMenuOpen" class="user-dropdown">
              <a href="#" class="dropdown-item">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                  <circle cx="12" cy="7" r="4" />
                </svg>
                <span>个人设置</span>
              </a>
              <a href="#" class="dropdown-item">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M21 12V7a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v5a2 2 0 0 0 2 2h2a1 1 0 0 1 1 1v3a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1v-1a2 2 0 0 1 2-2h18a2 2 0 0 1 2 2v1a1 1 0 0 1-1 1h-2a1 1 0 0 1-1-1v-3a1 1 0 0 1 1-1h2a2 2 0 0 0 2-2Z" />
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
          <div class="sidebar-content">
            <div v-for="section in filteredSidebar" :key="section.title" class="sidebar-section">
              <div class="section-title">{{ section.title }}</div>
              <ul class="section-menu">
                <li v-for="item in section.items" :key="item.id">
                  <a 
                    href="#" 
                    @click.prevent="navigateTo(item.route)"
                    :class="['menu-item', { active: currentPage === item.route }]"
                    :title="collapsed && !mobileSidebarOpen ? item.label : undefined"
                  >
                    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path :d="item.icon" />
                    </svg>
                    <span class="menu-text">{{ item.label }}</span>
                  </a>
                </li>
              </ul>
            </div>
          </div>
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

    <Toast ref="toastRef" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import Toast from '@/components/common/Toast.vue'
import { sidebarSections, pageTitles, pageToPath, pathToPage } from '@/config/menu'

const router = useRouter()
const route = useRoute()

const collapsed = ref(false)
const mobileSidebarOpen = ref(false)
const currentPage = ref('dataSourceHealth')
const currentNav = ref('multi-source')

// 权限过滤菜单
const filteredSidebar = computed(() => {
  const role = localStorage.getItem('auth_role')
  if (!role || role === 'admin') return sidebarSections
  const perms = JSON.parse(localStorage.getItem('auth_permissions') || '[]')
  return sidebarSections.map(section => ({
    ...section,
    items: section.items.filter(item =>
      !item.permissions || item.permissions.length === 0
        ? true
        : item.permissions.some(p => perms.includes(p))
    )
  })).filter(section => section.items.length > 0)
})
const userMenuOpen = ref(false)
const toastRef = ref(null)

const navItems = [
  { id: 'multi-source', label: '多源数据接入', href: '#multi-source' },
  { id: 'etl', label: 'ETL清洗', href: '#etl' },
  { id: 'schedule', label: '任务调度', href: '#schedule' },
  { id: 'visualization', label: '可视化分析', href: '#visualization' },
  { id: 'permission', label: '权限管理', href: '#permission' },
  { id: 'collaboration', label: '团队协同', href: '#collaboration' }
]

const currentPageTitle = computed(() => {
  const pageInfo = pageTitles[currentPage.value]
  return pageInfo ? pageInfo.title : '大数据协同管理'
})

const currentPageDescription = computed(() => {
  const pageInfo = pageTitles[currentPage.value]
  return pageInfo ? pageInfo.description : ''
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

const navigateTo = (page) => {
  currentPage.value = page
  mobileSidebarOpen.value = false
  router.push(pageToPath[page] || '/')
}

const showNotification = (message, type = 'success') => {
  const fn = ElMessage[type] || ElMessage.info
  fn(message)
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

defineExpose({ showNotification })

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
  window.removeEventListener('resize', handleResize)
})

watch(() => route.path, (newPath) => {
  currentPage.value = pathToPage[newPath] || 'dataSourceHealth'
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
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: 0 4px 20px rgba(30, 64, 175, 0.3);
  position: sticky;
  top: 0;
  z-index: 200;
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
  transition: all 200ms;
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
}

.logo-text {
  font-size: 16px;
  font-weight: 600;
}

.header-center {
  display: flex;
  gap: 24px;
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
  transition: all 200ms;
  position: relative;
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
  padding: 0 4px;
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
  transition: all 200ms;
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
  border-radius: 9999px;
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
  transition: all 200ms;
}

.dropdown-item:hover {
  background: #F3F4F6;
}

.main-content {
  display: flex;
  flex: 1;
  min-height: calc(100vh - 64px);
}

.app-sidebar {
  width: 220px;
  background: #FFFFFF;
  border-right: 1px solid #E5E7EB;
  padding: 16px 0;
  transition: all 300ms;
  overflow-y: auto;
  position: relative;
  z-index: 100;
}

.sidebar-collapsed {
  width: 64px;
}

.sidebar-mobile-open {
  position: fixed;
  left: 0;
  top: 64px;
  bottom: 0;
  width: 220px;
  z-index: 999;
}

.sidebar-content {
  padding: 0 8px;
}

.sidebar-section {
  margin-bottom: 24px;
}

.section-title {
  font-size: 11px;
  font-weight: 600;
  color: #9CA3AF;
  padding: 0 12px 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.section-menu {
  list-style: none;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  color: #6B7280;
  text-decoration: none;
  border-radius: 8px;
  transition: all 200ms;
  margin-bottom: 4px;
}

.menu-item:hover {
  background: #EFF6FF;
  color: #2563EB;
}

.menu-item.active {
  background: #EFF6FF;
  color: #2563EB;
}

.menu-text {
  font-size: 14px;
}

.sidebar-collapsed:not(.sidebar-mobile-open) .section-title,
.sidebar-collapsed:not(.sidebar-mobile-open) .menu-text {
  display: none;
}

.sidebar-collapsed:not(.sidebar-mobile-open) .menu-item {
  justify-content: center;
}

.sidebar-backdrop {
  position: fixed;
  top: 64px;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 998;
}

.page-content {
  flex: 1;
  padding: 24px;
  overflow-y: auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.page-title h1 {
  font-size: 28px;
  font-weight: 700;
  color: #1F2937;
  margin: 0 0 8px 0;
}

.page-description {
  font-size: 14px;
  color: #6B7280;
  margin: 0;
}

.page-actions {
  display: flex;
  gap: 12px;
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
    gap: 16px;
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
    top: 64px;
    bottom: 0;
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
