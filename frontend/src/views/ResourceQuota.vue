<template>
  <div class="page-container">
    <div class="page-header">
      <h1>资源配额与隔离</h1>
      <p>管理任务的计算资源配额、优先级和隔离策略</p>
    </div>

    <div class="section-card">
      <h2>任务资源配置</h2>
      
      <div class="grid-row">
        <div class="form-group">
          <label>CPU配额 (vCPU)</label>
          <input type="number" v-model="config.cpu" class="form-input" />
          <span class="hint">建议值: 2.0 vCPU, 当前集群平均使用率70%</span>
        </div>
        <div class="form-group">
          <label>内存配额 (GB)</label>
          <input type="number" v-model="config.memory" class="form-input" />
          <span class="hint">建议值: 4.0 GB, 当前集群平均使用率65%</span>
        </div>
      </div>

      <div class="grid-row">
        <div class="form-group">
          <label>队列优先级</label>
          <select v-model="config.priority" class="form-select">
            <option value="high">高</option>
            <option value="medium">中</option>
            <option value="low">低</option>
          </select>
          <span class="hint">高优先级任务可优先获得资源</span>
        </div>
        <div class="form-group">
          <label>并行度上限</label>
          <input type="number" v-model="config.parallelism" class="form-input" />
          <span class="hint">限制任务同时运行的实例数量</span>
        </div>
      </div>

      <div class="grid-row">
        <div class="form-group">
          <label>资源池选择</label>
          <select v-model="config.resourcePool" class="form-select">
            <option value="default">默认计算池</option>
            <option value="gpu">GPU计算池</option>
            <option value="high-memory">高内存计算池</option>
          </select>
          <span class="hint">选择任务运行的资源池</span>
        </div>
        <div class="form-group">
          <label>隔离队列</label>
          <select v-model="config.isolationQueue" class="form-select">
            <option value="none">无</option>
            <option value="isolated-1">隔离队列1</option>
            <option value="isolated-2">隔离队列2</option>
          </select>
          <span class="hint">分配至独立队列以实现更严格的隔离</span>
        </div>
      </div>

      <div class="grid-row">
        <div class="form-group">
          <label>降级策略</label>
          <select v-model="config.degradePolicy" class="form-select">
            <option value="none">不降级</option>
            <option value="reduce-cpu">降低CPU配额</option>
            <option value="reduce-memory">降低内存配额</option>
            <option value="delay">延迟执行</option>
          </select>
          <span class="hint">资源不足时自动采取的策略</span>
        </div>
        <div class="form-group">
          <label>预计等待时间</label>
          <input type="text" v-model="config.waitTime" class="form-input" readonly />
          <span class="hint">基于当前负载预估的等待时间</span>
        </div>
      </div>

      <div class="form-actions">
        <button class="btn btn-outline">校验配额</button>
        <button class="btn btn-primary">保存配置</button>
      </div>
    </div>

    <div class="section-card">
      <h2>资源使用概览</h2>
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">当前CPU使用率</div>
          <div class="stat-value">75%</div>
          <div class="stat-bar">
            <div class="stat-bar-fill" style="width: 75%"></div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-label">当前内存使用率</div>
          <div class="stat-value">70%</div>
          <div class="stat-bar">
            <div class="stat-bar-fill" style="width: 70%"></div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-label">队列中任务数</div>
          <div class="stat-value">8</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">历史账单(本月)</div>
          <div class="stat-value">¥1,233.50</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const config = reactive({
  cpu: 4,
  memory: 8,
  priority: 'medium',
  parallelism: 5,
  resourcePool: 'default',
  isolationQueue: 'none',
  degradePolicy: 'none',
  waitTime: '~ 5 分钟'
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

.grid-row {
  display: flex;
  gap: 24px;
  margin-bottom: 20px;
}

.form-group {
  flex: 1;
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

.hint {
  display: block;
  font-size: 12px;
  color: #9ca3af;
  margin-top: 4px;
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.stat-card {
  background: #f9fafb;
  border-radius: 8px;
  padding: 16px;
}

.stat-label {
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 12px;
}

.stat-bar {
  height: 6px;
  background: #e5e7eb;
  border-radius: 3px;
  overflow: hidden;
}

.stat-bar-fill {
  height: 100%;
  background: #2563eb;
  border-radius: 3px;
  transition: width 0.3s;
}
</style>