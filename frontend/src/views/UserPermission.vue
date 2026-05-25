<template>
  <div class="page-container">
    <div class="page-header">
      <h1>用户权限</h1>
      <p>部门项目隔离策略</p>
    </div>

    <div class="layout-container">
      <div class="org-tree">
        <div class="tree-header">组织架构</div>
        <ul class="tree-list">
          <li><a href="#" class="tree-item all-data">全部数据</a></li>
          <li><a href="#" class="tree-item all-data">全部数据</a></li>
          <li><a href="#" class="tree-item">市场部</a></li>
          <li>
            <a href="#" class="tree-item active">销售部</a>
            <ul class="sub-tree">
              <li><a href="#" class="tree-item">华东区</a></li>
              <li><a href="#" class="tree-item">上海分部</a></li>
              <li><a href="#" class="tree-item">上海分部</a></li>
            </ul>
          </li>
          <li><a href="#" class="tree-item">技术部</a></li>
          <li><a href="#" class="tree-item">项目A</a></li>
          <li><a href="#" class="tree-item">项目B</a></li>
        </ul>
      </div>

      <div class="policy-panel">
        <div class="panel-header">
          <h2>部门项目隔离策略 - 销售部</h2>
          <div class="panel-actions">
            <button class="btn btn-outline">刷新同步</button>
            <button class="btn btn-primary">保存策略</button>
          </div>
        </div>

        <div class="sync-info">
          <span>组织架构信息已同步。最新同步时间: 2024-01-15 11:00:00</span>
        </div>

        <div class="policy-section">
          <h3>数据访问权限</h3>
          <div class="permission-item">
            <label>可见数据域:</label>
            <select v-model="policy.dataScope" class="form-select">
              <option value="inherit">继承父级 (全部数据)</option>
              <option value="current">当前部门数据</option>
              <option value="custom">自定义</option>
            </select>
          </div>
          <div class="permission-item">
            <label>可见看板:</label>
            <select v-model="policy.dashboards" class="form-select">
              <option value="inherit">继承父级 (全部看板)</option>
              <option value="current">当前部门看板</option>
              <option value="custom">自定义</option>
            </select>
          </div>
          <div class="permission-item">
            <label>可见看板:</label>
            <select v-model="policy.tasks" class="form-select">
              <option value="inherit">继承父级 (全部任务)</option>
              <option value="current">当前部门任务</option>
              <option value="custom">自定义</option>
            </select>
          </div>
          <div class="permission-item">
            <label>可见任务:</label>
            <select v-model="policy.visibleTasks" class="form-select">
              <option value="inherit">继承父级 (全部任务)</option>
              <option value="current">当前部门任务</option>
              <option value="custom">自定义</option>
            </select>
          </div>
        </div>

        <div class="policy-section">
          <h3>策略生效与回滚</h3>
          <div class="policy-item">
            <label>策略模式:</label>
            <label class="checkbox-item">
              <input type="checkbox" v-model="policy.inherit" />
              <span>允许继承父级策略</span>
            </label>
          </div>
          <div class="time-range">
            <label>生效时间:</label>
            <div class="time-input-group">
              <input type="text" v-model="policy.startTime" class="time-input" placeholder="yyyy/mm/dd --:--" />
              <span>至</span>
              <input type="text" v-model="policy.endTime" class="time-input" placeholder="yyyy/mm/dd --:--" />
              <label class="checkbox-item">
                <input type="checkbox" v-model="policy.autoRollback" />
                <span>到期自动回滚</span>
              </label>
            </div>
          </div>
          <div class="tip-text">
            配置生效时间后，策略将在指定时间段内生效。如勾选"到期自动回滚"，到期后策略将自动恢复至生效前状态。
          </div>
        </div>

        <div class="policy-section">
          <h3>受影响用户列表</h3>
          <div class="user-list">
            <div class="user-item">张三 - 销售经理</div>
            <div class="user-item">李四 - 销售代表</div>
            <div class="user-item">王五 - 销售代表</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const policy = reactive({
  dataScope: 'inherit',
  dashboards: 'inherit',
  tasks: 'inherit',
  visibleTasks: 'inherit',
  inherit: false,
  startTime: '',
  endTime: '',
  autoRollback: false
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

.layout-container {
  display: grid;
  grid-template-columns: 240px 1fr;
  gap: 20px;
}

.org-tree {
  background: white;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.tree-header {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 12px;
}

.tree-list {
  list-style: none;
  padding-left: 8px;
}

.tree-list li {
  margin-bottom: 4px;
}

.tree-item {
  display: block;
  padding: 8px 12px;
  color: #4b5563;
  text-decoration: none;
  font-size: 13px;
  border-radius: 4px;
  transition: all 0.3s;
}

.tree-item:hover {
  background: #f3f4f6;
}

.tree-item.active {
  background: #eff6ff;
  color: #2563eb;
}

.tree-item.all-data {
  color: #9ca3af;
}

.sub-tree {
  list-style: none;
  padding-left: 20px;
  margin-top: 4px;
}

.policy-panel {
  background: white;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.panel-header h2 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.panel-actions {
  display: flex;
  gap: 12px;
}

.btn {
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 13px;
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

.sync-info {
  background: #f9fafb;
  padding: 10px 14px;
  border-radius: 6px;
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 20px;
}

.policy-section {
  margin-bottom: 24px;
}

.policy-section:last-child {
  margin-bottom: 0;
}

.policy-section h3 {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 12px 0;
}

.permission-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f3f4f6;
}

.permission-item label {
  font-size: 14px;
  color: #4b5563;
}

.form-select {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 13px;
  background: white;
  min-width: 200px;
}

.policy-item {
  margin-bottom: 16px;
}

.checkbox-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #374151;
}

.time-range {
  margin-bottom: 12px;
}

.time-input-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

.time-input {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 13px;
  width: 140px;
}

.tip-text {
  font-size: 12px;
  color: #9ca3af;
  background: #f9fafb;
  padding: 10px 14px;
  border-radius: 6px;
}

.user-list {
  background: #f9fafb;
  border-radius: 6px;
  padding: 8px;
}

.user-item {
  padding: 8px 12px;
  font-size: 13px;
  color: #4b5563;
  border-bottom: 1px solid #e5e7eb;
}

.user-item:last-child {
  border-bottom: none;
}
</style>