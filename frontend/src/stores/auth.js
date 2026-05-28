import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ROLE_PERMISSIONS } from '@/constants/permissions'
import { authService } from '@/services'
import { setToken, clearAuth, getToken } from '@/utils/request'

const ADMIN_BYPASS_TOKENS = new Set(['admin', '*'])

export const useAuthStore = defineStore('auth', () => {
  const token = ref('')
  const refreshToken = ref('')
  const username = ref('')
  const role = ref('')
  const permissions = ref([])
  const isSuperuser = ref(false)
  const isStaff = ref(false)
  // restore() 还没拉到 /auth/me/ 时为 false；用于守卫等待
  const profileLoaded = ref(false)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => isSuperuser.value || role.value === 'admin')

  function hasPermission(perm) {
    if (!perm) return true
    if (isAdmin.value) return true
    if (permissions.value.some(p => ADMIN_BYPASS_TOKENS.has(p))) return true
    return permissions.value.includes(perm)
  }

  function hasAnyPermission(perms) {
    if (!perms || perms.length === 0) return true
    if (isAdmin.value) return true
    return perms.some(p => hasPermission(p))
  }

  function hasAllPermissions(perms) {
    if (!perms || perms.length === 0) return true
    if (isAdmin.value) return true
    return perms.every(p => hasPermission(p))
  }

  function _applyProfile(data) {
    const user = data.user || {}
    username.value = user.username || username.value
    role.value = data.role || user.role || role.value || ''
    isSuperuser.value = !!user.is_superuser
    isStaff.value = !!user.is_staff
    permissions.value = Array.isArray(data.permissions)
      ? data.permissions
      : (ROLE_PERMISSIONS[role.value] || [])

    localStorage.setItem('auth_username', username.value || '')
    localStorage.setItem('auth_role', role.value || '')
    localStorage.setItem('auth_is_superuser', isSuperuser.value ? '1' : '0')
    localStorage.setItem('auth_is_staff', isStaff.value ? '1' : '0')
    localStorage.setItem('auth_permissions', JSON.stringify(permissions.value))
    profileLoaded.value = true

    if (process.env.NODE_ENV !== 'production') {
      // 开发期帮助调试，不打 token
      // eslint-disable-next-line no-console
      console.log('[auth] profile loaded', {
        role: role.value,
        isSuperuser: isSuperuser.value,
        isStaff: isStaff.value,
        permissionsCount: permissions.value.length,
      })
    }
  }

  async function login(credentials) {
    const res = await authService.login(credentials)
    token.value = res.access_token || res.token
    refreshToken.value = res.refresh_token
    setToken(token.value, refreshToken.value)
    _applyProfile(res)
  }

  async function fetchProfile() {
    try {
      const res = await authService.getProfile()
      _applyProfile(res)
      return true
    } catch (e) {
      return false
    }
  }

  async function refreshAccessToken() {
    try {
      const res = await authService.refreshToken(refreshToken.value)
      token.value = res.access_token || res.token
      refreshToken.value = res.refresh_token
      setToken(token.value, refreshToken.value)
      return true
    } catch {
      logout()
      return false
    }
  }

  function logout() {
    token.value = ''
    refreshToken.value = ''
    username.value = ''
    role.value = ''
    permissions.value = []
    isSuperuser.value = false
    isStaff.value = false
    profileLoaded.value = false
    clearAuth()
    localStorage.removeItem('auth_username')
    localStorage.removeItem('auth_role')
    localStorage.removeItem('auth_permissions')
    localStorage.removeItem('auth_is_superuser')
    localStorage.removeItem('auth_is_staff')
  }

  /**
   * 页面刷新后从 localStorage 恢复同步状态。
   * 返回 Promise：异步从 /auth/me/ 拉最新 profile，刷新内存与 localStorage。
   */
  function restore() {
    const savedToken = getToken()
    if (!savedToken) {
      profileLoaded.value = true  // 未登录态也算"已确定"，不会卡守卫
      return Promise.resolve(false)
    }
    token.value = savedToken
    role.value = localStorage.getItem('auth_role') || ''
    username.value = localStorage.getItem('auth_username') || ''
    isSuperuser.value = localStorage.getItem('auth_is_superuser') === '1'
    isStaff.value = localStorage.getItem('auth_is_staff') === '1'
    try {
      permissions.value = JSON.parse(localStorage.getItem('auth_permissions') || '[]') || []
    } catch {
      permissions.value = []
    }
    // 异步用真后端校正
    return fetchProfile()
  }

  return {
    token, refreshToken, username, role, permissions,
    isSuperuser, isStaff, profileLoaded,
    isLoggedIn, isAdmin,
    hasPermission, hasAnyPermission, hasAllPermissions,
    login, logout, restore, refreshAccessToken, fetchProfile,
  }
})
