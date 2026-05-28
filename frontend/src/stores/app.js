import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAppStore = defineStore('app', () => {
  const user = ref({
    id: 1,
    name: '管理员',
    email: 'admin@example.com',
    role: 'admin',
    avatar: null
  })

  const sidebarCollapsed = ref(false)
  const mobileSidebarOpen = ref(false)
  const currentPage = ref('dashboard')
  const loading = ref(false)
  
  const notifications = ref([
    {
      id: 1,
      type: 'success',
      title: '任务执行成功',
      message: 'MySQL数据同步任务已完成',
      time: '10分钟前',
      read: false
    },
    {
      id: 2,
      type: 'warning',
      title: '系统维护通知',
      message: '系统将于明天凌晨2点进行维护',
      time: '2小时前',
      read: false
    },
    {
      id: 3,
      type: 'error',
      title: '数据源异常',
      message: 'MongoDB数据源连接失败',
      time: '30分钟前',
      read: true
    }
  ])

  const unreadCount = computed(() => 
    notifications.value.filter(n => !n.read).length
  )

  const toggleSidebar = () => {
    if (window.innerWidth < 992) {
      mobileSidebarOpen.value = !mobileSidebarOpen.value
    } else {
      sidebarCollapsed.value = !sidebarCollapsed.value
    }
  }

  const closeMobileSidebar = () => {
    mobileSidebarOpen.value = false
  }

  const setCurrentPage = (page) => {
    currentPage.value = page
  }

  const setLoading = (status) => {
    loading.value = status
  }

  const markNotificationAsRead = (id) => {
    const notification = notifications.value.find(n => n.id === id)
    if (notification) {
      notification.read = true
    }
  }

  const markAllNotificationsAsRead = () => {
    notifications.value.forEach(n => n.read = true)
  }

  const removeNotification = (id) => {
    const index = notifications.value.findIndex(n => n.id === id)
    if (index > -1) {
      notifications.value.splice(index, 1)
    }
  }

  return {
    user,
    sidebarCollapsed,
    mobileSidebarOpen,
    currentPage,
    loading,
    notifications,
    unreadCount,
    toggleSidebar,
    closeMobileSidebar,
    setCurrentPage,
    setLoading,
    markNotificationAsRead,
    markAllNotificationsAsRead,
    removeNotification
  }
})