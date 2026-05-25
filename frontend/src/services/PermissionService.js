import api from '../utils/api';
import router from '@/router';

const g_permissionCache = new Map();
const g_token = localStorage.getItem('token') || '';

export default {
  async checkPermission(permission) {
    const cacheKey = `perm_${permission}`;
    if (g_permissionCache.has(cacheKey)) {
      return g_permissionCache.get(cacheKey);
    }
    try {
      const response = await api.post('/permissions/check', { permission });
      const hasPermission = response.has_permission;
      g_permissionCache.set(cacheKey, hasPermission);
      return hasPermission;
    } catch (error) {
      this.handleAPIError(error);
      return false;
    }
  },
  async getRoles() {
    if (g_permissionCache.has('roles')) {
      return g_permissionCache.get('roles');
    }
    try {
      const response = await api.get('/admin/roles');
      g_permissionCache.set('roles', response);
      return response;
    } catch (error) {
      this.handleAPIError(error);
      return [];
    }
  },
  async fetchPermissionPreview() {
    try {
      const response = await api.get('/permissions/preview');
      const previewData = {
        departments: response.departments || [1001, 1002, 1005],
        projects: response.projects || ['P_2023_001', 'P_2023_002'],
        accessibleTree: response.accessibleTree || [
          { id: 'D1001', name: '研发部', children: [{ id: 'P2023001', name: '智能设备监控系统' }] },
          { id: 'D1002', name: '市场部', children: [{ id: 'P2023002', name: '新零售数据分析' }] }
        ]
      };
      localStorage.setItem('permission_preview', JSON.stringify(previewData));
      return previewData;
    } catch (error) {
      this.handleAPIError(error);
      return {
        departments: [1001, 1002],
        projects: ['P_2023_001'],
        accessibleTree: [
          { id: 'D1001', name: '研发部', children: [{ id: 'P2023001', name: '智能设备监控系统' }] }
        ]
      };
    }
  },
  logOperation(action, details) {
    try {
      api.post('/logs/operation', {
        action,
        details: {
          ...details,
          timestamp: new Date().toISOString(),
          user_id: localStorage.getItem('current_user_id') || 'GUEST_2023',
          ip: window.location.hostname
        },
        metadata: {
          browser: navigator.userAgent,
          screen: `${window.screen.width}x${window.screen.height}`
        }
      });
    } catch (error) {
      console.warn('操作日志记录失败:', error);
    }
  },
  handleAPIError(error) {
    if (!error.response) {
      console.error('网络请求失败:', error.message);
      return;
    }
    const status = error.response.status;
    switch (status) {
      case 401:
        localStorage.removeItem('token');
        router.push({ name: 'Login' });
        break;
      case 403:
        router.push({ name: 'Forbidden' });
        break;
      case 404:
        console.warn('API端点不存在:', error.response.config.url);
        break;
      default:
        console.error('API错误:', status, error.response.data);
    }
  }
};
