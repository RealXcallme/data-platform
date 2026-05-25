import request from '@/utils/request'

export const authService = {
  login: (credentials) => request.post('/auth/login/', credentials),
  logout: () => request.post('/auth/logout/'),
  refreshToken: (refresh) => request.post('/auth/refresh/', { refresh }),
  getProfile: () => request.get('/auth/profile/'),
  changePassword: (data) => request.post('/auth/change-password/', data)
}
