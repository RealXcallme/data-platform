export function hasPermission(permission) {
  const role = localStorage.getItem('auth_role')
  if (!role) return false
  if (role === 'admin') return true

  const perms = JSON.parse(localStorage.getItem('auth_permissions') || '[]')
  return perms.includes(permission)
}

export function hasAnyPermission(permissions) {
  return permissions.some(p => hasPermission(p))
}

export function hasRole(role) {
  const currentRole = localStorage.getItem('auth_role')
  if (!currentRole) return false
  if (currentRole === 'admin') return true
  return currentRole === role
}
