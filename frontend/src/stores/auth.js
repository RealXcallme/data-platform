import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ROLE_PERMISSIONS } from '@/constants/permissions'
import { authService } from '@/services'
import { setToken, clearAuth, getToken } from '@/utils/request'

export const useAuthStore = defineStore('auth', () => {
  const token = ref('')
  const refreshToken = ref('')
  const username = ref('')
  const role = ref('')
  const permissions = ref([])

  const isLoggedIn = computed(() => !!token.value)

  // admin 永远全权限
  function hasPermission(perm) {
    if (role.value === 'admin') return true
    return permissions.value.includes(perm)
  }

  function hasAnyPermission(perms) {
    return perms.some(p => hasPermission(p))
  }

  function hasAllPermissions(perms) {
    if (!perms || perms.length === 0) return true
    return perms.every(p => hasPermission(p))
  }

  async function login(credentials) {
    const res = await authService.login(credentials)
    token.value = res.access_token || res.token  // JWT access_token
    refreshToken.value = res.refresh_token
    username.value = credentials.username
    role.value = res.role || res.user?.role || ''
    permissions.value = res.permissions || ROLE_PERMISSIONS[role.value] || []

    setToken(token.value, refreshToken.value)
    localStorage.setItem('auth_username', username.value)
    localStorage.setItem('auth_role', role.value)
    localStorage.setItem('auth_permissions', JSON.stringify(permissions.value))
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
    clearAuth()
    localStorage.removeItem('auth_username')
    localStorage.removeItem('auth_role')
    localStorage.removeItem('auth_permissions')
  }

  function restore() {
    const savedToken = getToken()
    const savedRole = localStorage.getItem('auth_role')
    const savedPerms = localStorage.getItem('auth_permissions')
    const savedUser = localStorage.getItem('auth_username')

    if (savedToken && savedRole) {
      token.value = savedToken
      role.value = savedRole
      username.value = savedUser || ''
      try { permissions.value = JSON.parse(savedPerms) || [] } catch { permissions.value = [] }
    }
  }

  return {
    token, refreshToken, username, role, permissions, isLoggedIn,
    hasPermission, hasAnyPermission, hasAllPermissions,
    login, logout, restore, refreshAccessToken,
  }
})
