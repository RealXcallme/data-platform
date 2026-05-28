import request from '@/utils/request'

export const securityService = {
  me: () => request.get('/security/me/'),
  listUsers: (params) => request.get('/security/users/', { params }),
  listRoles: () => request.get('/security/roles/'),
  audit: (params) => request.get('/security/audit/', { params }),
  userPermissions: (userId) => request.get(`/security/user/${userId}/permissions`),
  checkPermission: (userId, data) => request.post(`/security/user/${userId}/check-permission`, data),
  organizationStructure: () => request.get('/security/organization/structure'),
  organizationTree: () => request.get('/security/organization/tree'),
  updateUserRole: (userId, data) => request.patch(`/security/user/${userId}/role/`, data),
}
