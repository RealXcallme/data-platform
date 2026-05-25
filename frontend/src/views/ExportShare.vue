<template>
  <div class="page-container">
    <div class="page-header">
      <h1>可视化分析 - 导出与分享控制</h1>
      <p>大数据协同管理软件V1.0 - 灵活导出数据与安全分享您的分析结果</p>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>导出与分享</h2>
        <button class="close-btn">关闭</button>
      </div>

      <div class="form-grid">
        <div class="form-group">
          <label>导出格式</label>
          <select v-model="exportConfig.format" class="form-select">
            <option value="png">PNG图片</option>
            <option value="pdf">PDF文档</option>
            <option value="csv">CSV数据</option>
            <option value="excel">Excel表格</option>
          </select>
        </div>
        <div class="form-group">
          <label>数据范围</label>
          <select v-model="exportConfig.range" class="form-select">
            <option value="current">当前视图</option>
            <option value="all">全部数据</option>
            <option value="custom">自定义范围</option>
          </select>
        </div>
        <div class="form-group">
          <label>敏感字段脱敏</label>
          <select v-model="exportConfig.mask" class="form-select">
            <option value="auto">自动检测与脱敏</option>
            <option value="manual">手动配置</option>
            <option value="none">不脱敏</option>
          </select>
        </div>
      </div>

      <div class="form-grid">
        <div class="form-group">
          <label>生成分享链接</label>
          <input type="text" v-model="exportConfig.shareLink" class="form-input" readonly placeholder="点击生成后显示" />
        </div>
        <div class="form-group">
          <label>链接有效期</label>
          <select v-model="exportConfig.expire" class="form-select">
            <option value="1h">1小时</option>
            <option value="24h">24小时</option>
            <option value="7d">7天</option>
            <option value="30d">30天</option>
            <option value="never">永不过期</option>
          </select>
        </div>
      </div>

      <div class="form-grid">
        <div class="form-group">
          <label>访问密码（选填）</label>
          <input type="password" v-model="exportConfig.password" class="form-input" placeholder="选填" />
        </div>
        <div class="form-group">
          <label>IP白名单（可选）</label>
          <input type="text" v-model="exportConfig.whitelist" class="form-input" placeholder="多个IP用逗号分隔" />
        </div>
      </div>

      <div class="form-group">
        <label>发送至邮箱（可选）</label>
        <input type="text" v-model="exportConfig.email" class="form-input" placeholder="请输入邮箱地址" />
      </div>

      <div class="tip-box">
        提示: 非CSV格式导出，脱敏设置将仅在生成CSV时生效。
      </div>

      <div class="form-actions">
        <button class="btn btn-outline">生成分享链接</button>
        <button class="btn btn-primary">开始导出</button>
      </div>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>最近导出与分享操作</h2>
        <button class="btn btn-primary">查看完整审计日志</button>
      </div>
      <table class="history-table">
        <thead>
          <tr>
            <th>操作类型</th>
            <th>时间</th>
            <th>格式/链接</th>
            <th>状态</th>
            <th>操作者</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(record, index) in historyRecords" :key="index">
            <td>{{ record.type }}</td>
            <td>{{ record.time }}</td>
            <td>{{ record.format }}</td>
            <td><span class="status-badge success">{{ record.status }}</span></td>
            <td>{{ record.operator }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const exportConfig = reactive({
  format: 'png',
  range: 'current',
  mask: 'auto',
  shareLink: '',
  expire: '1h',
  password: '',
  whitelist: '',
  email: ''
})

const historyRecords = [
  { type: '导出', time: '2024-01-15 11:05:10', format: 'PNG (当前视图)', status: '完成', operator: '管理员' },
  { type: '导出', time: '2024-01-15 10:30:25', format: 'CSV (全部数据)', status: '完成', operator: '管理员' }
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

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-header h2 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.close-btn {
  padding: 6px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  background: white;
  font-size: 13px;
  cursor: pointer;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 16px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  font-size: 13px;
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
}

.form-select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  background: white;
}

.tip-box {
  background: #dbeafe;
  padding: 12px 16px;
  border-radius: 6px;
  font-size: 13px;
  color: #1e40af;
  margin-bottom: 20px;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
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

.status-badge.success {
  background: #d1fae5;
  color: #065f46;
}
</style>