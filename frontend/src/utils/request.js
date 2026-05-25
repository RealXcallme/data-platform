import axios from 'axios'
import { normalizeError } from './error'
import { notifyError, notifyErrorWithTrace } from './notify'

const request = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
    'X-System-Version': 'DG-ML-SYS-V1.0',
    'X-Client-ID': 'web-client-bigdata-v1.0'
  }
})

// ---------- request interceptor ----------
request.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) config.headers.Authorization = `Bearer ${token}`
    const role = localStorage.getItem('auth_role')
    if (role) config.headers['X-Role'] = role
    return config
  },
  error => Promise.reject(error)
)

// ---------- response interceptor ----------
let isRefreshing = false
let pendingRequests = []

request.interceptors.response.use(
  response => {
    const data = response.data
    if (data && typeof data === 'object') {
      if (data.code === 200 || data.code === '200') {
        return data.data !== undefined ? data.data : data
      }
    }
    return data
  },
  async error => {
    const originalRequest = error.config
    const parsed = normalizeError(error)

    // 401 auto-refresh
    if (parsed.code === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          pendingRequests.push({ resolve, reject })
        }).then(token => {
          originalRequest.headers.Authorization = `Bearer ${token}`
          return request(originalRequest)
        })
      }

      originalRequest._retry = true
      isRefreshing = true

      const refreshToken = localStorage.getItem('refresh_token')
      if (refreshToken) {
        try {
          const res = await axios.post('/api/v1/auth/refresh/', { refresh: refreshToken })
          const newToken = res.data?.data?.access_token || res.data?.access_token
          if (newToken) {
            localStorage.setItem('token', newToken)
            pendingRequests.forEach(p => p.resolve(newToken))
            pendingRequests = []
            isRefreshing = false
            originalRequest.headers.Authorization = `Bearer ${newToken}`
            return request(originalRequest)
          }
        } catch {}
      }

      // refresh failed → full logout
      isRefreshing = false
      pendingRequests = []
      localStorage.removeItem('token')
      localStorage.removeItem('refresh_token')
      localStorage.removeItem('auth_role')
      localStorage.removeItem('auth_permissions')
      window.location.href = '/login'
      return Promise.reject(parsed)
    }

    handleError(parsed)
    return Promise.reject(parsed)
  }
)

function handleError(err) {
  if (err.code === 401) {
    localStorage.removeItem('token')
    localStorage.removeItem('auth_role')
    localStorage.removeItem('auth_permissions')
    if (window.location.pathname !== '/login') {
      window.location.href = '/login'
    }
    return
  }

  if (err.code === 403) {
    notifyError(err.message || '没有访问权限')
    return
  }

  if (err.code >= 500) {
    const msg = err.traceId
      ? `服务器错误，请稍后重试 (Trace: ${err.traceId.slice(0, 8)})`
      : '服务器错误，请稍后重试'
    notifyError(msg)
    return
  }

  if (err.code === 0) {
    notifyError(err.message || '网络异常，请检查连接')
    return
  }

  notifyError(err.message || '请求失败')
}

// ---------- 便捷方法 ----------
request.upload = (url, file, config = {}) => {
  const formData = new FormData()
  formData.append('file', file)
  return request.post(url, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    ...config
  })
}

request.download = (url, params = {}, config = {}) => {
  return request.get(url, { params, responseType: 'blob', ...config })
}

// ---------- token 管理 ----------
export function setToken(token, refreshToken) {
  localStorage.setItem('token', token)
  if (refreshToken) localStorage.setItem('refresh_token', refreshToken)
}

export function getToken() { return localStorage.getItem('token') }

export function clearAuth() {
  localStorage.removeItem('token')
  localStorage.removeItem('refresh_token')
  localStorage.removeItem('current_user')
}

export function getCurrentUser() {
  try { const user = localStorage.getItem('current_user'); return user ? JSON.parse(user) : null }
  catch { return null }
}

export function setCurrentUser(user) {
  localStorage.setItem('current_user', JSON.stringify(user))
}

export default request
