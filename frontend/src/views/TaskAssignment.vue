<template>
  <div class="page-container">
    <div class="page-header">
      <h1>任务分配与跟踪</h1>
      <p>协同管理软件V1.0 - 实时跟踪团队任务进度</p>
    </div>

    <div class="filter-bar">
      <div class="filter-group">
        <label>成员</label>
        <select v-model="filters.member" class="form-select">
          <option value="all">所有成员</option>
          <option value="zhangsan">张三</option>
          <option value="lisi">李四</option>
          <option value="wangwu">王五</option>
        </select>
      </div>
      <div class="filter-group">
        <label>项目/数据集</label>
        <select v-model="filters.project" class="form-select">
          <option value="all">所有关联对象</option>
          <option value="user_dataset">用户数据集</option>
          <option value="sales_report">销售看板</option>
        </select>
      </div>
      <div class="filter-group">
        <label>状态</label>
        <select v-model="filters.status" class="form-select">
          <option value="all">所有状态</option>
          <option value="pending">待处理</option>
          <option value="in_progress">进行中</option>
          <option value="completed">已完成</option>
        </select>
      </div>
      <div class="filter-group">
        <label>截止日期</label>
        <input type="text" v-model="filters.dueDate" class="form-input date-input" placeholder="yyyy/mm/dd" />
      </div>
      <button class="btn btn-primary">筛选</button>
      <button class="btn btn-outline">重置</button>
    </div>

    <div class="kanban-board">
      <div class="kanban-column">
        <div class="column-header">
          <h3>待处理</h3>
          <span class="task-count">(3)</span>
          <button class="add-btn">+</button>
        </div>
        <div class="task-list">
          <div v-for="(task, index) in pendingTasks" :key="index" class="task-card">
            <h4>{{ task.title }}</h4>
            <div class="task-meta">
              <span class="meta-item">截止: {{ task.dueDate }}</span>
              <span class="meta-item">负责人: {{ task.owner }}</span>
            </div>
            <div class="task-tags">
              <span :class="['tag', task.priority]">{{ task.priorityText }}</span>
              <span class="tag etl">{{ task.type }}</span>
            </div>
          </div>
        </div>
      </div>

      <div class="kanban-column">
        <div class="column-header">
          <h3>进行中</h3>
          <span class="task-count">(2)</span>
        </div>
        <div class="task-list">
          <div v-for="(task, index) in inProgressTasks" :key="index" class="task-card">
            <h4>{{ task.title }}</h4>
            <div class="task-meta">
              <span class="meta-item">截止: {{ task.dueDate }}</span>
              <span class="meta-item">负责人: {{ task.owner }}</span>
            </div>
            <div class="task-tags">
              <span :class="['tag', task.priority]">{{ task.priorityText }}</span>
              <span class="tag database">{{ task.type }}</span>
            </div>
          </div>
        </div>
      </div>

      <div class="kanban-column">
        <div class="column-header">
          <h3>已完成</h3>
          <span class="task-count">(5)</span>
        </div>
        <div class="task-list">
          <div v-for="(task, index) in completedTasks" :key="index" class="task-card completed">
            <h4>{{ task.title }}</h4>
            <div class="task-meta">
              <span class="meta-item">截止: {{ task.dueDate }}</span>
              <span class="meta-item">负责人: {{ task.owner }}</span>
            </div>
            <div class="task-tags">
              <span class="tag deployed">{{ task.type }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const filters = reactive({
  member: 'all',
  project: 'all',
  status: 'all',
  dueDate: ''
})

const pendingTasks = [
  { title: '完成用户数据清洗流程', dueDate: '2024-03-10', owner: '张三', priority: 'high', priorityText: '高优先级', type: 'ETL' },
  { title: '生成月度销售报告', dueDate: '2024-03-12', owner: '李四', priority: 'medium', priorityText: '中优先级', type: '报告' },
  { title: '配置Kafka数据源', dueDate: '2024-03-15', owner: '王五', priority: 'high', priorityText: '高优先级', type: 'ETL' }
]

const inProgressTasks = [
  { title: '优化SQL查询性能', dueDate: '2024-03-08', owner: '张三', priority: 'medium', priorityText: '中优先级', type: '数据库' },
  { title: '开发实时监控面板', dueDate: '2024-03-11', owner: '李四', priority: 'high', priorityText: '高优先级', type: '可视化' }
]

const completedTasks = [
  { title: '部署新版本API', dueDate: '2024-03-05', owner: '王五', type: '部署' },
  { title: '集成用户反馈数据', dueDate: '2024-03-06', owner: '张三', type: '数据处理' },
  { title: '调整告警阈值', dueDate: '2024-03-07', owner: '李四', type: '监控' },
  { title: '创建项目X数据权限', dueDate: '2024-03-07', owner: '王五', type: '权限' }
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

.filter-bar {
  display: flex;
  align-items: center;
  gap: 20px;
  background: white;
  padding: 16px 24px;
  border-radius: 8px;
  margin-bottom: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 10px;
}

.filter-group label {
  font-size: 14px;
  font-weight: 500;
  color: #4b5563;
}

.form-select {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  background: white;
}

.form-input {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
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

.kanban-board {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.kanban-column {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.column-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
}

.column-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.task-count {
  font-size: 14px;
  color: #6b7280;
}

.add-btn {
  margin-left: auto;
  width: 28px;
  height: 28px;
  border: 1px dashed #d1d5db;
  border-radius: 50%;
  background: white;
  font-size: 18px;
  color: #6b7280;
  cursor: pointer;
}

.task-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.task-card {
  background: #f9fafb;
  border-radius: 8px;
  padding: 16px;
  border-left: 4px solid #e5e7eb;
}

.task-card.completed {
  opacity: 0.7;
}

.task-card h4 {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 12px 0;
}

.task-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-bottom: 12px;
}

.meta-item {
  font-size: 12px;
  color: #6b7280;
}

.task-tags {
  display: flex;
  gap: 8px;
}

.tag {
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.tag.high {
  background: #fee2e2;
  color: #b91c1c;
}

.tag.medium {
  background: #fef3c7;
  color: #d97706;
}

.tag.etl {
  background: #dbeafe;
  color: #1e40af;
}

.tag.report {
  background: #d1fae5;
  color: #065f46;
}

.tag.database {
  background: #ede9fe;
  color: #6d28d9;
}

.tag.visualization {
  background: #fecaca;
  color: #dc2626;
}

.tag.deployed {
  background: #d1fae5;
  color: #065f46;
}
</style>