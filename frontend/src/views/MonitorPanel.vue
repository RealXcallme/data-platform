<template>
  <div class="page-container">
    <div class="page-header">
      <h1>实时运行监控面板</h1>
      <p>监控任务执行状态、耗时、日志，支持操作与回放</p>
    </div>

    <div class="search-bar">
      <div class="search-group">
        <input type="text" v-model="search.taskId" class="search-input" placeholder="请输入任务ID或名称" />
      </div>
      <div class="search-group">
        <input type="text" v-model="search.tag" class="search-input" placeholder="如: ETL, Sync" />
      </div>
      <div class="search-group">
        <input type="text" v-model="search.owner" class="search-input" placeholder="请输入负责人姓名" />
      </div>
      <div class="search-group">
        <input type="text" v-model="search.date" class="search-input date-picker" placeholder="yyyy/mm/dd --:--" />
      </div>
      <button class="btn btn-primary search-btn">搜索</button>
      <button class="btn btn-secondary">重置</button>
    </div>

    <div class="task-cards">
      <div class="task-card running">
        <div class="task-header">
          <span class="task-name">用户数据同步</span>
          <span class="status-badge running">运行中</span>
        </div>
        <div class="task-time">01:15:30</div>
        <div class="task-meta">已耗时 / 总耗时</div>
      </div>

      <div class="task-card completed">
        <div class="task-header">
          <span class="task-name">订单数据清洗</span>
          <span class="status-badge completed">已完成</span>
        </div>
        <div class="task-time">00:45:10</div>
        <div class="task-meta">已耗时00:45:10</div>
      </div>

      <div class="task-card failed">
        <div class="task-header">
          <span class="task-name">报表生成任务</span>
          <span class="status-badge failed">失败</span>
        </div>
        <div class="task-time">15:30:00</div>
        <div class="task-meta">执行至90% - 错误</div>
      </div>

      <div class="task-card timeout">
        <div class="task-header">
          <span class="task-name">实时告警处理</span>
          <span class="status-badge timeout">超时终止</span>
        </div>
        <div class="task-time">02:00:00</div>
        <div class="task-meta">长时间无输出</div>
      </div>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>任务时间轴回放</h2>
        <div class="zoom-controls">
          <button class="zoom-btn">1x</button>
          <button class="zoom-btn active">2x</button>
          <button class="zoom-btn">5x</button>
          <button class="zoom-btn">10x</button>
          <button class="zoom-btn">20x</button>
          <button class="zoom-btn">50x</button>
        </div>
      </div>
      <div class="timeline">
        <div class="timeline-track">
          <div class="timeline-progress" style="width: 75%"></div>
          <div class="timeline-markers">
            <div class="marker" style="left: 10%"></div>
            <div class="marker" style="left: 35%"></div>
            <div class="marker" style="left: 55%"></div>
            <div class="marker" style="left: 80%"></div>
            <div class="marker current" style="left: 75%"></div>
          </div>
        </div>
      </div>
    </div>

    <div class="bottom-section">
      <div class="section-card detail-card">
        <div class="card-header">
          <h2>节点执行详情 (用户数据同步)</h2>
          <span class="status-badge running">运行中</span>
        </div>
        <div class="detail-content">
          <div class="detail-row">
            <span class="detail-label">任务ID</span>
            <span class="detail-value">TSK1001 | 负责人: 张三</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">开始时间</span>
            <span class="detail-value">2024-01-15 10:00:00</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">当前状态</span>
            <span class="detail-value">正在解析数据</span>
          </div>
        </div>
      </div>

      <div class="section-card chart-card">
        <h2>耗时曲线 (用户数据同步)</h2>
        <div class="chart-placeholder">
          <div class="chart-bar">
            <div class="bar" style="height: 40%"></div>
          </div>
          <div class="chart-bar">
            <div class="bar" style="height: 60%"></div>
          </div>
          <div class="chart-bar">
            <div class="bar" style="height: 80%"></div>
          </div>
          <div class="chart-bar">
            <div class="bar" style="height: 55%"></div>
          </div>
          <div class="chart-bar">
            <div class="bar" style="height: 90%"></div>
          </div>
          <div class="chart-bar">
            <div class="bar" style="height: 70%"></div>
          </div>
          <div class="chart-bar">
            <div class="bar" style="height: 85%"></div>
          </div>
          <div class="chart-bar">
            <div class="bar current" style="height: 75%"></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const search = reactive({
  taskId: '',
  tag: '',
  owner: '',
  date: ''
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

.search-bar {
  display: flex;
  gap: 16px;
  align-items: center;
  margin-bottom: 24px;
  padding: 16px 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.search-group {
  flex: 1;
}

.search-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.3s;
}

.search-input:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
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

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
}

.btn-secondary:hover {
  background: #e5e7eb;
}

.task-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.task-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  border-left: 4px solid;
}

.task-card.running {
  border-left-color: #3b82f6;
}

.task-card.completed {
  border-left-color: #10b981;
}

.task-card.failed {
  border-left-color: #ef4444;
}

.task-card.timeout {
  border-left-color: #f59e0b;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.task-name {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
}

.status-badge {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 12px;
  font-weight: 500;
}

.status-badge.running {
  background: #dbeafe;
  color: #1d4ed8;
}

.status-badge.completed {
  background: #d1fae5;
  color: #065f46;
}

.status-badge.failed {
  background: #fee2e2;
  color: #b91c1c;
}

.status-badge.timeout {
  background: #fef3c7;
  color: #d97706;
}

.task-time {
  font-size: 32px;
  font-weight: 700;
  color: #1f2937;
  font-family: monospace;
  margin-bottom: 4px;
}

.task-meta {
  font-size: 12px;
  color: #6b7280;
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

.zoom-controls {
  display: flex;
  gap: 8px;
}

.zoom-btn {
  padding: 6px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  font-size: 12px;
  background: white;
  cursor: pointer;
  transition: all 0.3s;
}

.zoom-btn:hover {
  background: #f3f4f6;
}

.zoom-btn.active {
  background: #2563eb;
  color: white;
  border-color: #2563eb;
}

.timeline {
  padding: 20px 0;
}

.timeline-track {
  position: relative;
  height: 12px;
  background: #e5e7eb;
  border-radius: 6px;
  overflow: visible;
}

.timeline-progress {
  height: 100%;
  background: #2563eb;
  border-radius: 6px;
}

.timeline-markers {
  position: absolute;
  top: -6px;
  left: 0;
  width: 100%;
  height: 100%;
}

.marker {
  position: absolute;
  width: 18px;
  height: 18px;
  background: white;
  border: 2px solid #9ca3af;
  border-radius: 50%;
  transform: translateX(-50%);
}

.marker.current {
  background: #2563eb;
  border-color: #2563eb;
  box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.2);
}

.bottom-section {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.detail-content {
  padding-top: 12px;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #f3f4f6;
}

.detail-row:last-child {
  border-bottom: none;
}

.detail-label {
  font-size: 13px;
  color: #6b7280;
}

.detail-value {
  font-size: 13px;
  color: #1f2937;
  font-weight: 500;
}

.chart-placeholder {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  height: 150px;
  padding-top: 20px;
}

.chart-bar {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  height: 100%;
  justify-content: flex-end;
}

.bar {
  width: 60%;
  background: #2563eb;
  border-radius: 4px 4px 0 0;
  transition: height 0.3s;
}

.bar.current {
  background: #10b981;
}
</style>