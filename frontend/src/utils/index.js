const debounce = (fn, delay = 300) => {
  let timer = null
  return function (...args) {
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => {
      fn.apply(this, args)
    }, delay)
  }
}

const throttle = (fn, limit = 300) => {
  let inThrottle = false
  return function (...args) {
    if (!inThrottle) {
      fn.apply(this, args)
      inThrottle = true
      setTimeout(() => (inThrottle = false), limit)
    }
  }
}

const formatDate = (date, format = 'YYYY-MM-DD HH:mm:ss') => {
  if (!date) return ''
  const d = new Date(date)
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hours = String(d.getHours()).padStart(2, '0')
  const minutes = String(d.getMinutes()).padStart(2, '0')
  const seconds = String(d.getSeconds()).padStart(2, '0')
  
  return format
    .replace('YYYY', year)
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hours)
    .replace('mm', minutes)
    .replace('ss', seconds)
}

const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const generateId = () => {
  return Date.now().toString(36) + Math.random().toString(36).substr(2)
}

const deepClone = (obj) => {
  return JSON.parse(JSON.stringify(obj))
}

const isEmpty = (value) => {
  if (value === null || value === undefined) return true
  if (typeof value === 'string') return value.trim() === ''
  if (Array.isArray(value)) return value.length === 0
  if (typeof value === 'object') return Object.keys(value).length === 0
  return false
}

const validateEmail = (email) => {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return re.test(email)
}

const validatePhone = (phone) => {
  const re = /^1[3-9]\d{9}$/
  return re.test(phone)
}

const getStatusText = (status) => {
  const statusMap = {
    'pending': '待处理',
    'in_progress': '进行中',
    'completed': '已完成',
    'failed': '失败',
    'success': '成功',
    'warning': '警告',
    'error': '错误',
    'normal': '正常',
    'active': '有效',
    'inactive': '无效'
  }
  return statusMap[status] || status
}

const getStatusClass = (status) => {
  const classMap = {
    'pending': 'status-pending',
    'in_progress': 'status-progress',
    'completed': 'status-success',
    'failed': 'status-error',
    'success': 'status-success',
    'warning': 'status-warning',
    'error': 'status-error',
    'normal': 'status-success',
    'active': 'status-success',
    'inactive': 'status-disabled'
  }
  return classMap[status] || 'status-default'
}

const sortBy = (arr, key, order = 'asc') => {
  return [...arr].sort((a, b) => {
    const aVal = a[key]
    const bVal = b[key]
    if (aVal < bVal) return order === 'asc' ? -1 : 1
    if (aVal > bVal) return order === 'asc' ? 1 : -1
    return 0
  })
}

const groupBy = (arr, key) => {
  return arr.reduce((acc, item) => {
    const groupKey = item[key]
    if (!acc[groupKey]) acc[groupKey] = []
    acc[groupKey].push(item)
    return acc
  }, {})
}

const flatten = (arr, key = 'children') => {
  const result = []
  const stack = [...arr]
  while (stack.length) {
    const item = stack.pop()
    result.push(item)
    if (item[key] && Array.isArray(item[key])) {
      stack.push(...item[key])
    }
  }
  return result.reverse()
}

const truncateText = (text, maxLength = 100, suffix = '...') => {
  if (!text) return ''
  return text.length > maxLength ? text.substring(0, maxLength) + suffix : text
}

const parseQueryString = (query) => {
  if (!query) return {}
  const result = {}
  const params = query.replace(/^\?/, '').split('&')
  params.forEach(param => {
    const [key, value] = param.split('=')
    result[key] = decodeURIComponent(value)
  })
  return result
}

const buildQueryString = (params) => {
  if (!params || typeof params !== 'object') return ''
  const pairs = []
  Object.keys(params).forEach(key => {
    if (params[key] !== null && params[key] !== undefined) {
      pairs.push(`${key}=${encodeURIComponent(params[key])}`)
    }
  })
  return pairs.length ? '?' + pairs.join('&') : ''
}

export {
  debounce,
  throttle,
  formatDate,
  formatFileSize,
  generateId,
  deepClone,
  isEmpty,
  validateEmail,
  validatePhone,
  getStatusText,
  getStatusClass,
  sortBy,
  groupBy,
  flatten,
  truncateText,
  parseQueryString,
  buildQueryString
}