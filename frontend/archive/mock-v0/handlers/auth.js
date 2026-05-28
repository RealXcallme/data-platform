// Auth mock handlers
import { users, delay, ok, fail, fakeJWT, parseBody } from '../store'
import { ROLE_PERMISSIONS } from '@/constants/permissions'

export const authRoutes = {
  'POST /auth/login/': async (config) => {
    const { username, password } = parseBody(config.data)
    const user = Object.values(users).find(u => u.username === username && u.password === password)
    if (!user) return [401, fail(401, '用户名或密码错误')]
    const token = fakeJWT({ user_id: user.id, username: user.username, role: user.role })
    const refresh = fakeJWT({ user_id: user.id, type: 'refresh' })
    await delay(300)
    const { password: _, ...profile } = user
    const perms = ROLE_PERMISSIONS[user.role] || []
    return [200, ok({
      token,
      refresh_token: refresh,
      user: profile,
      role: user.role,
      permissions: perms,
    })]
  },

  'GET /auth/profile/': async () => {
    await delay(100)
    const { password: _, ...profile } = users.admin
    const perms = ROLE_PERMISSIONS[users.admin.role] || []
    return [200, ok({ ...profile, permissions: perms })]
  },

  'POST /auth/refresh/': async () => {
    const token = fakeJWT({ user_id: 1, username: 'admin', role: 'admin' })
    return [200, ok({ token, refresh_token: fakeJWT({ user_id: 1, type: 'refresh' }) })]
  },
}
