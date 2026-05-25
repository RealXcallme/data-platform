<template>
  <div class="page-container">
    <div class="card">
      <div class="card-header">
        <div class="card-title-section">
          <h3 class="card-title">健康检查策略配置</h3>
          <p class="card-subtitle">配置数据源健康检查的检测策略和通知规则</p>
        </div>
      </div>
      <div class="card-body">
        <div class="form-grid">
          <div class="form-group">
            <label class="form-label">检查周期(分钟)</label>
            <input 
              v-model="config.checkInterval" 
              type="number" 
              class="form-control"
              :min="1"
              :max="60"
            />
            <p class="form-hint">建议设置为5-10分钟</p>
          </div>
          <div class="form-group">
            <label class="form-label">超时阈值(毫秒)</label>
            <input 
              v-model="config.timeoutThreshold" 
              type="number" 
              class="form-control"
              :min="500"
              :max="30000"
            />
            <p class="form-hint">默认2000毫秒</p>
          </div>
          <div class="form-group">
            <label class="form-label">通知通道</label>
            <select v-model="config.notificationChannel" class="form-select">
              <option value="all">全部通道</option>
              <option value="email">邮件通知</option>
              <option value="sms">短信通知</option>
              <option value="system">系统消息</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">连续失败次数阈值</label>
            <input 
              v-model="config.failureThreshold" 
              type="number" 
              class="form-control"
              :min="1"
              :max="10"
            />
            <p class="form-hint">超过此阈值将触发告警</p>
          </div>
        </div>
        <div class="form-actions">
          <button class="btn btn-secondary" @click="resetConfig">取消</button>
          <button class="btn btn-primary" @click="saveConfig">保存配置</button>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div class="card-title-section">
          <h3 class="card-title">数据源健康状态</h3>
          <p class="card-subtitle">{{ dataSources.length }} 个数据源监控中</p>
        </div>
        <div class="card-actions">
          <button class="btn btn-secondary" @click="refreshStatus">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="23 4 23 10 17 10"></polyline>
              <polyline points="1 20 1 14 7 14"></polyline>
              <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path>
            </svg>
            刷新状态
          </button>
          <button class="btn btn-primary" @click="exportReport">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
              <polyline points="7 10 12 15 17 10"></polyline>
              <line x1="12" y1="15" x2="12" y2="3"></line>
            </svg>
            导出报表
          </button>
        </div>
      </div>
      <div class="card-body">
        <div class="status-summary">
          <div class="summary-item healthy">
            <span class="summary-count">{{ healthyCount }}</span>
            <span class="summary-label">健康</span>
          </div>
          <div class="summary-item warning">
            <span class="summary-count">{{ warningCount }}</span>
            <span class="summary-label">检测中</span>
          </div>
          <div class="summary-item error">
            <span class="summary-count">{{ errorCount }}</span>
            <span class="summary-label">异常</span>
          </div>
          <div class="summary-item info">
            <span class="summary-count">{{ unknownCount }}</span>
            <span class="summary-label">未知</span>
          </div>
        </div>
        <div class="table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>数据源名称</th>
                <th>类型</th>
                <th>最后检查时间</th>
                <th>响应耗时(MS)</th>
                <th>状态</th>
                <th>连续失败次数</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr 
                v-for="item in dataSources" 
                :key="item.name"
                :class="['table-row', item.status]"
              >
                <td>
                  <div class="cell-content">
                    <span class="status-indicator" :class="item.status"></span>
                    <span class="item-name">{{ item.name }}</span>
                  </div>
                </td>
                <td>
                  <span class="type-badge">{{ item.type }}</span>
                </td>
                <td>{{ item.lastCheckTime }}</td>
                <td :class="{ 'highlight': item.responseTime && item.responseTime < 200 }">
                  {{ item.responseTime || '-' }}
                </td>
                <td>
                  <span :class="['status-badge', item.status]">
                    {{ getStatusText(item.status) }}
                  </span>
                </td>
                <td>{{ item.failureCount || '-' }}</td>
                <td>
                  <div class="action-buttons">
                    <button class="action-btn" @click="viewLogs(item)">
                      <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"></path>
                        <polyline points="14 2 14 8 20 8"></polyline>
                        <line x1="16" y1="13" x2="8" y2="13"></line>
                        <line x1="16" y1="17" x2="8" y2="17"></line>
                        <polyline points="10 9 9 9 8 9"></polyline>
                      </svg>
                      日志
                    </button>
                    <button class="action-btn" @click="testConnection(item)">
                      <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="22" y1="11.08" x2="12" y2="20.08"></line>
                        <line x1="16.5" y1="8.5" x2="7.5" y2="17.5"></line>
                        <circle cx="12" cy="12" r="3"></circle>
                      </svg>
                      测试
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'

const config = reactive({
  checkInterval: 5,
  timeoutThreshold: 2000,
  notificationChannel: 'all',
  failureThreshold: 3
})

const originalConfig = { ...config }

const dataSources = ref([
  {
    name: 'MySQL-主库',
    type: 'MySQL',
    lastCheckTime: '2024-01-15 11:05:10',
    responseTime: '-',
    status: 'checking',
    failureCount: 0
  },
  {
    name: 'Oracle-DW',
    type: 'Oracle',
    lastCheckTime: '2024-01-15 11:05:10',
    responseTime: '-',
    status: 'unknown',
    failureCount: '-'
  },
  {
    name: 'PostgreSQL-报表',
    type: 'PostgreSQL',
    lastCheckTime: '2024-01-15 11:05:08',
    responseTime: 156,
    status: 'healthy',
    failureCount: 0
  },
  {
    name: 'Kafka-stream',
    type: 'Kafka',
    lastCheckTime: '2024-01-15 11:05:12',
    responseTime: 97,
    status: 'healthy',
    failureCount: 0
  },
  {
    name: 'MongoDB-日志',
    type: 'MongoDB',
    lastCheckTime: '2024-01-15 11:05:05',
    responseTime: '-',
    status: 'abnormal',
    failureCount: 3
  },
  {
    name: 'Elasticsearch',
    type: 'Elasticsearch',
    lastCheckTime: '2024-01-15 11:05:11',
    responseTime: 234,
    status: 'healthy',
    failureCount: 0
  }
])

const healthyCount = computed(() => dataSources.value.filter(d => d.status === 'healthy').length)
const warningCount = computed(() => dataSources.value.filter(d => d.status === 'checking').length)
const errorCount = computed(() => dataSources.value.filter(d => d.status === 'abnormal').length)
const unknownCount = computed(() => dataSources.value.filter(d => d.status === 'unknown').length)

const getStatusText = (status) => {
  const statusMap = {
    checking: '检测中',
    healthy: '健康',
    unknown: '未知',
    abnormal: '异常'
  }
  return statusMap[status] || status
}

const saveConfig = () => {
  console.log('保存配置:', config)
}

const resetConfig = () => {
  Object.assign(config, originalConfig)
}

const refreshStatus = () => {
  console.log('刷新状态')
}

const exportReport = () => {
  console.log('导出报表')
}

const viewLogs = (item) => {
  console.log('查看日志:', item.name)
}

const testConnection = (item) => {
  console.log('测试连接:', item.name)
}
</script>

<style scoped>
.page-container {
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px 24px;
  border-bottom: 1px solid #f3f4f6;
}

.card-title-section {
  flex: 1;
}

.card-title {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 4px 0;
}

.card-subtitle {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}

.card-actions {
  display: flex;
  gap: 12px;
}

.card-body {
  padding: 24px;
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-primary {
  background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
  color: #fff;
  box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35);
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 6px 20px rgba(37, 99, 235, 0.45);
}

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
  border: 1px solid #e5e7eb;
}

.btn-secondary:hover:not(:disabled) {
  background: #e5e7eb;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  margin-bottom: 8px;
}

.form-control,
.form-select {
  padding: 10px 14px;
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.2s ease;
  background: #fff;
}

.form-control:focus,
.form-select:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.form-select {
  background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 20 20'%3e%3cpath stroke='%236b7280' stroke-linecap='round' stroke-linejoin='round' stroke-width='1.5' d='M6 8l4 4 4-4'/%3e%3c/svg%3e");
  background-position: right 10px center;
  background-repeat: no-repeat;
  background-size: 16px;
  padding-right: 40px;
  appearance: none;
}

.form-hint {
  font-size: 12px;
  color: #9ca3af;
  margin-top: 6px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #f3f4f6;
}

.status-summary {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
}

.summary-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px;
  border-radius: 12px;
  background: #f9fafb;
}

.summary-item .summary-count {
  font-size: 28px;
  font-weight: 700;
}

.summary-item .summary-label {
  font-size: 13px;
  color: #6b7280;
  margin-top: 4px;
}

.summary-item.healthy .summary-count {
  color: #10b981;
}

.summary-item.warning .summary-count {
  color: #f59e0b;
}

.summary-item.error .summary-count {
  color: #ef4444;
}

.summary-item.info .summary-count {
  color: #6b7280;
}

.table-container {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 14px 16px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
}

.data-table th {
  background: #f9fafb;
  font-weight: 600;
  color: #6b7280;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.table-row:hover {
  background: #f9fafb;
}

.table-row.abnormal {
  background: #fef2f2;
}

.table-row.abnormal:hover {
  background: #fee2e2;
}

.cell-content {
  display: flex;
  align-items: center;
  gap: 10px;
}

.status-indicator {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-indicator.healthy {
  background: #10b981;
  box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.2);
}

.status-indicator.checking {
  background: #2563eb;
  animation: pulse 2s infinite;
}

.status-indicator.abnormal {
  background: #ef4444;
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.2);
}

.status-indicator.unknown {
  background: #9ca3af;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.item-name {
  font-weight: 500;
  color: #1f2937;
}

.type-badge {
  display: inline-block;
  padding: 4px 10px;
  background: #eff6ff;
  color: #2563eb;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: 9999px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge.healthy {
  background: #ecfdf5;
  color: #065f46;
}

.status-badge.checking {
  background: #eff6ff;
  color: #1d4ed8;
}

.status-badge.abnormal {
  background: #fee2e2;
  color: #b91c1c;
}

.status-badge.unknown {
  background: #f3f4f6;
  color: #6b7280;
}

.status-badge.checking::before,
.status-badge.healthy::before {
  content: '';
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
}

.status-badge.checking::before {
  animation: pulse 2s infinite;
}

.data-table td.highlight {
  color: #10b981;
  font-weight: 600;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px;
  background: transparent;
  border: none;
  border-radius: 6px;
  font-size: 12px;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn:hover {
  background: #f3f4f6;
  color: #2563eb;
}

@media (max-width: 1200px) {
  .form-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
  
  .card-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .card-actions {
    flex-wrap: wrap;
  }
  
  .status-summary {
    flex-wrap: wrap;
  }
  
  .summary-item {
    min-width: calc(50% - 8px);
  }
}
</style>