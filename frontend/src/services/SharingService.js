import api from '../utils/api';

const g_shared_configs_cache = new Map();
const g_notification_queue = [];

function generateUniqueShareId() {
  const timestamp = Date.now().toString(36);
  const randomPart = Math.floor(Math.random() * 100000).toString(36).padStart(5, '0');
  return `sh-${timestamp}-${randomPart}`;
}

function saveCacheToDisk() {
  try {
    const cacheData = Array.from(g_shared_configs_cache.entries());
    localStorage.setItem('g_shared_configs_cache', JSON.stringify(cacheData));
  } catch (e) {
    console.warn('Local storage write failed:', e);
  }
}

function getUserRole(userId) {
  const user = JSON.parse(localStorage.getItem('user_info'));
  return user?.role || 'guest';
}

async function checkPermission(shareId, userId) {
  let config = g_shared_configs_cache.get(shareId);
  if (!config) {
    try {
      const response = await api.get(`/share/${shareId}`);
      if (!response) {
        throw new Error('Share not found');
      }
      config = response;
      g_shared_configs_cache.set(shareId, config);
      saveCacheToDisk();
    } catch (error) {
      console.error('Failed to fetch share config:', error);
      return false;
    }
  }
  if (config.permissionLevel === 'public') {
    return true;
  }
  if (Array.isArray(config.allowedUsers) && config.allowedUsers.includes(userId)) {
    return true;
  }
  const userRole = getUserRole(userId);
  if (Array.isArray(config.allowedRoles) && config.allowedRoles.includes(userRole)) {
    return true;
  }
  return false;
}

export async function createShareLink(resourceId, options = {}) {
  if (!resourceId || typeof resourceId !== 'string') {
    throw new Error('Invalid resource ID');
  }
  const defaultOptions = {
    expiresAfterDays: 7,
    maxAccessCount: 100,
    permissionLevel: 'view',
    description: '',
    createdBy: 'current_user_placeholder'
  };
  const config = {
    ...defaultOptions,
    ...options,
    createdAt: Date.now(),
    lastAccessed: null,
    accessCount: 0
  };
  const shareId = generateUniqueShareId();
  g_shared_configs_cache.set(shareId, config);
  saveCacheToDisk();
  try {
    const response = await api.post('/share/create', { resourceId, shareId, config });
    if (!response) {
      throw new Error(`API error: ${response.status}`);
    }
    return shareId;
  } catch (error) {
    console.error('Failed to create share link:', error);
    g_shared_configs_cache.delete(shareId);
    saveCacheToDisk();
    throw error;
  }
}

export function sendNotification(type, message, metadata = {}) {
  const notification = {
    id: `${Date.now()}${Math.random().toString(36).slice(2)}`,
    type,
    message,
    timestamp: new Date().toISOString(),
    ...metadata
  };
  g_notification_queue.push(notification);
  updateNotificationsUI(notification);
}

function updateNotificationsUI(notification) {
  if (notification.type === 'error') {
    console.error(`[NOTIFICATION] ${notification.message}`);
  } else {
    console.log(`[NOTIFICATION] ${notification.message}`);
  }
}

export async function revokeShare(shareId) {
  try {
    g_shared_configs_cache.delete(shareId);
    saveCacheToDisk();
    const response = await api.delete(`/share/${shareId}`);
    if (!response) {
      throw new Error(`Revoke failed: ${response.status}`);
    }
    sendNotification('success', `共享已撤销: ${shareId}`);
    return true;
  } catch (error) {
    console.error('Revoke failed:', error);
    sendNotification('error', `撤销共享失败: ${error.message}`);
    return false;
  }
}

export function initSharingService() {
  try {
    const cacheData = localStorage.getItem('g_shared_configs_cache');
    if (cacheData) {
      const entries = JSON.parse(cacheData);
      for (const [id, config] of entries) {
        g_shared_configs_cache.set(id, config);
      }
    }
  } catch (e) {
    console.warn('Cache load failed:', e);
  }
}
