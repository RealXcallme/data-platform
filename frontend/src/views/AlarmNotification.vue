<template>
  <div class="page-container">
    <div class="page-header">
      <h1>告警通知集成配置</h1>
      <p>配置告警规则、通知渠道及发送策略，确保任务异常时及时响应。</p>
    </div>

    <div class="section-card">
      <h2>告警策略配置</h2>
      <div class="form-grid">
        <div class="form-group">
          <label>策略名称</label>
          <input type="text" v-model="strategy.name" class="form-input" placeholder="例如：核心任务失败告警" />
        </div>
        <div class="form-group">
          <label>通知渠道</label>
          <select v-model="strategy.channel" class="form-select">
            <option value="dingtalk">钉钉</option>
            <option value="wechat">企业微信</option>
            <option value="email">邮箱</option>
            <option value="sms">短信</option>
          </select>
        </div>
        <div class="form-group">
          <label>Webhook/收件人</label>
          <input type="text" v-model="strategy.webhook" class="form-input" placeholder="输入钉钉/企业微信Webhook地址或邮箱地址" />
        </div>
        <div class="form-group">
          <label>敏感凭证 (可选)</label>
          <input type="text" v-model="strategy.credential" class="form-input" placeholder="如邮箱密码、API Secret" />
        </div>
        <div class="form-group">
          <label>触发条件</label>
          <div class="checkbox-group">
            <label class="checkbox-item">
              <input type="checkbox" v-model="strategy.triggers.failure" />
              <span>失败</span>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="strategy.triggers.delay" />
              <span>延迟</span>
            </label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="strategy.triggers.resource" />
              <span>重试耗尽</span>
            </label>
          </div>
        </div>
        <div class="form-group">
          <label>静默期 (分钟)</label>
          <input type="number" v-model="strategy.silencePeriod" class="form-input" />
        </div>
        <div class="form-group">
          <label>启用备用通道</label>
          <div class="checkbox-item">
            <input type="checkbox" v-model="strategy.enableBackup" />
            <span>启用</span>
          </div>
        </div>
        <div class="form-group">
          <label>发送失败重试次数</label>
          <input type="number" v-model="strategy.retryCount" class="form-input" />
        </div>
      </div>
      <div class="form-actions">
        <button class="btn btn-primary">保存策略</button>
        <button class="btn btn-outline">连通性测试</button>
      </div>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>告警历史记录</h2>
        <div class="search-bar">
          <input type="text" v-model="search.keyword" class="search-input" placeholder="搜索任务名称..." />
          <input type="text" v-model="search.date" class="search-input date-picker" placeholder="yyyy/mm/dd" />
          <button class="btn btn-primary">导出</button>
        </div>
      </div>
      <table class="history-table">
        <thead>
          <tr>
            <th>时间</th>
            <th>任务名称</th>
            <th>告警类型</th>
            <th>通道</th>
            <th>状态</th>
            <th>详情</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(record, index) in historyRecords" :key="index">
            <td>{{ record.time }}</td>
            <td>{{ record.taskName }}</td>
            <td>{{ record.type }}</td>
            <td>{{ record.channel }}</td>
            <td><span class="status-badge sent">{{ record.status }}</span></td>
            <td><a href="#" class="detail-link">查看</a></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const strategy = reactive({
  name: '',
  channel: 'dingtalk',
  webhook: '',
  credential: '',
  triggers: {
    failure: true,
    delay: true,
    resource: false
  },
  silencePeriod: 5,
  enableBackup: false,
  retryCount: 3
})

const search = reactive({
  keyword: '',
  date: ''
})

const historyRecords = [
  { time: '2024-01-15 11:05:30', taskName: '用户数据ETL清洗', type: '任务失败', channel: '钉钉', status: '已发送' },
  { time: '2024-01-15 11:05:30', taskName: '用户数据ETL清洗', type: '任务失败', channel: '钉钉', status: '已发送' }
]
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

.section-card {
  background: white;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-bottom: 24px;
}

.section-card h2 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 20px 0;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  margin-bottom: 8px;
}

.form-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.3s;
  box-sizing: border-box;
}

.form-input:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.form-select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  background: white;
  transition: border-color 0.3s;
}

.form-select:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.checkbox-group {
  display: flex;
  gap: 20px;
}

.checkbox-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #374151;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid #f3f4f6;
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
  color: #2563eb;
  border: 1px solid #2563eb;
}

.btn-outline:hover {
  background: #eff6ff;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.search-bar {
  display: flex;
  gap: 12px;
  align-items: center;
}

.search-input {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 13px;
}

.history-table {
  width: 100%;
  border-collapse: collapse;
}

.history-table th,
.history-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  font-size: 14px;
}

.history-table th {
  font-weight: 600;
  color: #6b7280;
  background: #f9fafb;
}

.history-table td {
  color: #374151;
}

.status-badge {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 12px;
  font-weight: 500;
}

.status-badge.sent {
  background: #fef3c7;
  color: #d97706;
}

.detail-link {
  color: #2563eb;
  text-decoration: none;
  font-size: 13px;
}
</style>