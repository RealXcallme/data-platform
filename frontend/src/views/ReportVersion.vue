<template>
  <div class="page-container">
    <div class="page-header">
      <h1>报告版本管理</h1>
      <p>协同工作空间 - 管理您的报告历史版本</p>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>销售分析报告</h2>
        <div class="card-actions">
          <button class="btn btn-primary">保存为新版本</button>
          <button class="btn btn-outline">查看草稿</button>
        </div>
      </div>

      <div class="version-list">
        <div v-for="(version, index) in versions" :key="index" class="version-item" :class="{ latest: version.latest }">
          <div class="version-header">
            <span class="version-tag">{{ version.tag }}</span>
            <span class="version-title">{{ version.title }}</span>
            <span v-if="version.latest" class="latest-badge">最新</span>
          </div>
          <div class="version-info">
            <span>修改人: {{ version.author }}</span>
            <span>|</span>
            <span>修改时间: {{ version.time }}</span>
          </div>
          <div class="version-actions">
            <button class="action-btn">查看</button>
            <button class="action-btn">对比</button>
            <button class="action-btn rollback">回滚</button>
          </div>
        </div>
      </div>
    </div>

    <div class="section-card">
      <h2>最近活动</h2>
      <table class="activity-table">
        <thead>
          <tr>
            <th>活动类型</th>
            <th>报告名称</th>
            <th>版本</th>
            <th>操作人</th>
            <th>时间</th>
            <th>状态</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(activity, index) in activities" :key="index">
            <td>{{ activity.type }}</td>
            <td>{{ activity.report }}</td>
            <td>{{ activity.version }}</td>
            <td>{{ activity.operator }}</td>
            <td>{{ activity.time }}</td>
            <td><span :class="['status-badge', activity.status]">{{ activity.statusText }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
const versions = [
  { tag: 'v1.5', title: '优化了图表展示逻辑，提升渲染性能', author: '张三', time: '2024-01-15 14:30:00', latest: true },
  { tag: 'v1.4', title: '更新了Q4销售数据，增加了地区对比分析', author: '李四', time: '2024-01-14 09:00:00', latest: false },
  { tag: 'v1.3', title: '修复了数据加载错误，调整了报表布局', author: '王五', time: '2024-01-12 11:20:00', latest: false },
  { tag: 'v1.0', title: '初始版本创建，包含基础销售指标', author: '系统', time: '2024-01-10 10:00:00', latest: false }
]

const activities = [
  { type: '版本创建', report: '销售分析报告', version: 'v1.5', operator: '张三', time: '2024-01-15 14:30:00', status: 'success', statusText: '成功' },
  { type: '版本回滚', report: '销售分析报告', version: 'v1.4', operator: '张三(确认)', time: '2024-01-15 14:35:00', status: 'completed', statusText: '已完成' },
  { type: '版本对比', report: '销售分析报告', version: 'v1.4 vs v1.3', operator: '王五', time: '2024-01-13 15:00:00', status: 'success', statusText: '完成' }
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
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.card-actions {
  display: flex;
  gap: 12px;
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

.version-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.version-item {
  background: #f9fafb;
  border-radius: 8px;
  padding: 16px;
  border-left: 4px solid #e5e7eb;
}

.version-item.latest {
  border-left-color: #2563eb;
  background: #eff6ff;
}

.version-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.version-tag {
  font-size: 13px;
  font-weight: 600;
  color: #2563eb;
  background: #dbeafe;
  padding: 4px 10px;
  border-radius: 4px;
}

.version-title {
  font-size: 14px;
  font-weight: 500;
  color: #1f2937;
}

.latest-badge {
  font-size: 12px;
  color: #10b981;
  background: #d1fae5;
  padding: 4px 10px;
  border-radius: 4px;
  margin-left: auto;
}

.version-info {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 12px;
}

.version-actions {
  display: flex;
  gap: 12px;
}

.action-btn {
  padding: 6px 14px;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  font-size: 13px;
  background: white;
  cursor: pointer;
  transition: all 0.3s;
}

.action-btn:hover {
  background: #f3f4f6;
}

.action-btn.rollback {
  color: #2563eb;
  border-color: #2563eb;
}

.section-card h2 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 20px 0;
}

.activity-table {
  width: 100%;
  border-collapse: collapse;
}

.activity-table th,
.activity-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  font-size: 14px;
}

.activity-table th {
  font-weight: 600;
  color: #6b7280;
  background: #f9fafb;
}

.activity-table td {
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

.status-badge.completed {
  background: #dbeafe;
  color: #1e40af;
}
</style>