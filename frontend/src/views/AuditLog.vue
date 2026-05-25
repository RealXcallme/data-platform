<template>
  <div class="page-container">
    <div class="page-header">
      <h1>操作日志审计报表</h1>
      <p>精细化追踪用户行为，确保数据安全与合规</p>
    </div>

    <div class="search-card">
      <div class="search-row">
        <div class="search-group">
          <label>查询用户</label>
          <input type="text" v-model="search.username" class="form-input" placeholder="请输入用户名或ID" />
        </div>
        <div class="search-group">
          <label>操作模块</label>
          <select v-model="search.module" class="form-select">
            <option value="all">全部模块</option>
            <option value="permission">权限管理</option>
            <option value="data">数据接入</option>
            <option value="etl">ETL清洗</option>
            <option value="visualization">可视化分析</option>
          </select>
        </div>
        <div class="search-group">
          <label>操作类型</label>
          <select v-model="search.type" class="form-select">
            <option value="all">全部类型</option>
            <option value="access">访问</option>
            <option value="export">导出</option>
            <option value="modify">修改</option>
            <option value="create">创建</option>
          </select>
        </div>
        <div class="search-group">
          <label>时间范围</label>
          <div class="date-range">
            <input type="text" v-model="search.startDate" class="form-input date-input" placeholder="yyyy/mm/dd --:--" />
            <span>至</span>
            <input type="text" v-model="search.endDate" class="form-input date-input" placeholder="yyyy/mm/dd --:--" />
          </div>
        </div>
      </div>
      <div class="search-row">
        <div class="search-group full-width">
          <label>资源/关键词</label>
          <input type="text" v-model="search.keyword" class="form-input" placeholder="搜索日志内容" />
        </div>
        <div class="search-actions">
          <button class="btn btn-primary">查询</button>
          <button class="btn btn-outline">重置</button>
        </div>
      </div>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>操作日志详情</h2>
        <div class="card-actions">
          <button class="btn btn-outline">导出CSV</button>
          <button class="btn btn-outline">导出PDF</button>
          <span class="hint-text">超大时间窗口将自动分段查询</span>
          <button class="btn btn-primary">保存为模板</button>
        </div>
      </div>
      <table class="log-table">
        <thead>
          <tr>
            <th>时间</th>
            <th>用户</th>
            <th>模块</th>
            <th>操作类型</th>
            <th>资源</th>
            <th>详情/关键词</th>
            <th>状态</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(log, index) in logList" :key="index" :class="{ highlight: log.highlight }">
            <td>{{ log.time }}</td>
            <td>{{ log.user }}</td>
            <td>{{ log.module }}</td>
            <td>{{ log.type }}</td>
            <td><span :class="{ 'highlight-text': log.resourceHighlight }">{{ log.resource }}</span></td>
            <td>{{ log.detail }}</td>
            <td><span :class="['status-badge', log.status]">{{ log.statusText }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const search = reactive({
  username: '',
  module: 'all',
  type: 'all',
  startDate: '',
  endDate: '',
  keyword: ''
})

const logList = [
  { time: '2024-01-15 14:30:15', user: '张三', module: '权限管理', type: '访问', resource: '用户列表', resourceHighlight: false, detail: '查看用户"李四"的权限详情', status: 'success', statusText: '成功', highlight: false },
  { time: '2024-01-15 14:28:01', user: '李四', module: '数据接入', type: '导出', resource: 'MySQL-主库数据', resourceHighlight: false, detail: '导出100万条记录 (高风险)', status: 'warning', statusText: '异常', highlight: true },
  { time: '2024-01-15 14:25:50', user: '王五', module: 'ETL清洗', type: '修改', resource: '清洗规则-用户数据', resourceHighlight: false, detail: '更新字段映射规则', status: 'success', statusText: '成功', highlight: false },
  { time: '2024-01-15 14:25:50', user: '王五', module: 'ETL清洗', type: '修改', resource: '清洗规则-用户数据', resourceHighlight: false, detail: '更新字段映射规则', status: 'success', statusText: '成功', highlight: false },
  { time: '2024-01-15 14:20:05', user: '张三', module: '可视化分析', type: '创建', resource: '销售报表-月度趋势', resourceHighlight: false, detail: '创建新可视化看板', status: 'success', statusText: '成功', highlight: false },
  { time: '2024-01-15 14:18:33', user: '赵六 (审计员)', module: '权限管理', type: '访问', resource: '敏感数据_用户ID', resourceHighlight: true, detail: '查看用户"李四"的敏感字段访问记录', status: 'success', statusText: '成功', highlight: false }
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

.search-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-bottom: 24px;
}

.search-row {
  display: flex;
  gap: 20px;
  margin-bottom: 16px;
}

.search-row:last-child {
  margin-bottom: 0;
}

.search-group {
  flex: 1;
}

.search-group.full-width {
  flex: 3;
}

.search-group label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #4b5563;
  margin-bottom: 8px;
}

.form-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  box-sizing: border-box;
}

.form-select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  background: white;
}

.date-range {
  display: flex;
  align-items: center;
  gap: 12px;
}

.date-input {
  flex: 1;
}

.search-actions {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.btn {
  padding: 10px 20px;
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

.section-card {
  background: white;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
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

.card-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.hint-text {
  font-size: 13px;
  color: #9ca3af;
}

.log-table {
  width: 100%;
  border-collapse: collapse;
}

.log-table th,
.log-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  font-size: 14px;
}

.log-table th {
  font-weight: 600;
  color: #6b7280;
  background: #f9fafb;
}

.log-table td {
  color: #374151;
}

.log-table .highlight {
  background: #fef3c7;
}

.highlight-text {
  color: #ef4444;
  font-weight: 500;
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

.status-badge.warning {
  background: #fef3c7;
  color: #d97706;
}
</style>