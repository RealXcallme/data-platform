<template>
  <div class="page-container">
    <div class="page-header">
      <h1>协作空间公告</h1>
      <p>发布、管理和查阅团队重要通知。</p>
    </div>

    <div class="action-bar">
      <button class="btn btn-primary" @click="handleCreateAnnouncement">发布新公告</button>
      <button class="btn btn-outline" @click="handleRefresh">刷新列表</button>
    </div>

    <div class="announcement-list">
      <div v-for="(announcement, index) in announcements" :key="index" class="announcement-card">
        <div class="card-header">
          <h2 class="announcement-title">{{ announcement.title }}</h2>
          <div class="meta-info">
            <span>发布人: {{ announcement.author }}</span>
            <span>|</span>
            <span>发布时间: {{ formatDate(announcement.createdAt) }}</span>
            <span>|</span>
            <span>有效期: {{ formatDate(announcement.expireAt) }}</span>
          </div>
        </div>
        <div class="card-content">
          <p v-html="announcement.content"></p>
          <div v-if="announcement.imageUrl" class="maintenance-image">{{ announcement.imageUrl }}</div>
        </div>
        <div class="card-footer">
          <div class="attachment" v-if="announcement.attachment">
            <a href="#" class="attachment-link">{{ announcement.attachment }}</a>
          </div>
          <div class="read-status">
            <span class="status-badge read">已读: {{ announcement.readCount }}</span>
            <span class="status-badge unread">未读: {{ announcement.unreadCount }}</span>
            <button class="btn btn-outline" @click="handleViewReaders(announcement.id)">查看名单</button>
            <button class="btn btn-outline" @click="handleRemind(announcement.id)">再次提醒</button>
            <button class="btn btn-outline" @click="handleRecall(announcement.id)">撤回公告</button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      <span>加载中...</span>
    </div>

    <div v-if="error" class="error-message">
      {{ error }}
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { collaborationService } from '@/services'
import { formatDate } from '@/utils'

const announcements = ref([])
const loading = ref(false)
const error = ref('')

const fetchAnnouncements = async () => {
  loading.value = true
  error.value = ''
  try {
    const data = await collaborationService.listAnnouncements({ page: 1, pageSize: 20 })
    announcements.value = data.data || data
  } catch (err) {
    console.error('Failed to fetch announcements:', err)
    error.value = err.message || '获取公告列表失败'
    announcements.value = [
      {
        id: 1,
        title: '重要通知：关于系统维护的公告',
        author: '张三',
        createdAt: '2024-01-15T09:00:00',
        expireAt: '2024-01-20T23:59:59',
        content: '<p>尊敬的各位用户：</p><p>为提升系统性能与稳定性，我们将于2024年1月16日 02:00 - 04:00进行系统维护。在此期间，系统将暂停服务。由此带来的不便，请谅解。</p><p>本次维护内容包括：</p><ul><li>数据库性能优化</li><li>安全补丁更新</li><li>服务器配置调整</li><li>如需帮助，请联系系统管理员。</li></ul>',
        attachment: '系统维护计划.pdf',
        readCount: 58,
        unreadCount: 3,
        imageUrl: 'Maintenance Image'
      },
      {
        id: 2,
        title: '团队活动通知：季度团建',
        author: '李四',
        createdAt: '2024-01-14T17:00:00',
        expireAt: '2024-01-18T17:00:00',
        content: '<p>各位同事：</p><p>为了增进团队凝聚力，公司将于本周五（1月19日）下午组织季度团建活动，地点暂定为XX公园。具体活动内容与时间安排将后续通知。</p><p>请大家踊跃报名参加！</p>',
        attachment: null,
        readCount: 62,
        unreadCount: 0,
        imageUrl: null
      }
    ]
  } finally {
    loading.value = false
  }
}

const handleCreateAnnouncement = () => {
  console.log('Create announcement')
}

const handleRefresh = () => {
  fetchAnnouncements()
}

const handleViewReaders = (id) => {
  console.log('View readers for announcement:', id)
}

const handleRemind = (id) => {
  console.log('Remind for announcement:', id)
}

const handleRecall = (id) => {
  console.log('Recall announcement:', id)
}

onMounted(() => {
  fetchAnnouncements()
})
</script>

<style scoped>
.page-container {
  padding: 24px;
  min-height: calc(100vh - 60px);
  background: #f5f7fa;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px 0;
}

.page-header p {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}

.action-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.btn {
  padding: 10px 24px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  border: none;
  transition: all 0.3s;
}

.btn-primary {
  background: #2563eb;
  color: white;
}

.btn-primary:hover {
  background: #1d4ed8;
}

.btn-outline {
  background: white;
  color: #374151;
  border: 1px solid #e5e7eb;
}

.btn-outline:hover {
  background: #f3f4f6;
}

.announcement-list {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.announcement-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.card-header {
  border-bottom: 2px solid #2563eb;
  padding: 20px 24px;
  background: #f9fafb;
}

.announcement-title {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 12px 0;
}

.meta-info {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 13px;
  color: #6b7280;
}

.card-content {
  padding: 24px;
}

.card-content p {
  margin: 0 0 12px 0;
  color: #374151;
  line-height: 1.7;
}

.card-content ul {
  margin: 0 0 12px 0;
  padding-left: 20px;
}

.card-content li {
  margin-bottom: 8px;
}

.maintenance-image {
  width: 400px;
  height: 200px;
  background: linear-gradient(135deg, #e5e7eb 0%, #f3f4f6 100%);
  border: 1px dashed #d1d5db;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 16px;
  color: #9ca3af;
  font-size: 14px;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  border-top: 1px solid #f3f4f6;
  background: #f9fafb;
}

.attachment {
  display: flex;
  align-items: center;
}

.attachment-link {
  color: #2563eb;
  text-decoration: none;
  font-size: 14px;
}

.attachment-link:hover {
  text-decoration: underline;
}

.read-status {
  display: flex;
  align-items: center;
  gap: 12px;
}

.status-badge {
  font-size: 12px;
  padding: 6px 12px;
  border-radius: 12px;
  font-weight: 500;
}

.status-badge.read {
  background: #d1fae5;
  color: #065f46;
}

.status-badge.unread {
  background: #fee2e2;
  color: #b91c1c;
}

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #2563eb;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error-message {
  background: #fee2e2;
  color: #b91c1c;
  padding: 16px;
  border-radius: 6px;
  text-align: center;
}
</style>