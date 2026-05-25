<template>
  <div class="page-container">
    <div class="page-header">
      <h1>任务调度</h1>
      <p>大数据协同管理软件V1.0 - 智能任务调度与监控</p>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>依赖编排与链路</h2>
        <div class="card-actions">
          <button class="btn btn-outline">校验</button>
          <button class="btn btn-primary">保存</button>
        </div>
      </div>

      <div class="orchestration-canvas">
        <div class="canvas-placeholder">
          <div class="placeholder-icon">📋</div>
          <p>拖拽节点以构建依赖链，或使用右侧属性面板新建/配置节点。</p>
        </div>
      </div>
    </div>

    <div class="section-card">
      <h2>节点属性设置</h2>
      <div class="form-row">
        <div class="form-group">
          <label>节点名称</label>
          <input type="text" v-model="node.name" class="form-input" />
        </div>
        <div class="form-group">
          <label>节点类型</label>
          <select v-model="node.type" class="form-select">
            <option value="dataSource">数据源</option>
            <option value="etl">ETL处理</option>
            <option value="filter">数据过滤</option>
            <option value="output">输出节点</option>
          </select>
        </div>
      </div>
      <div class="form-row">
        <div class="form-group">
          <label>执行顺序</label>
          <input type="number" v-model="node.order" class="form-input" />
        </div>
        <div class="form-group">
          <label>重试次数</label>
          <input type="number" v-model="node.retryCount" class="form-input" />
        </div>
      </div>
      <div class="form-row">
        <div class="form-group">
          <label>超时时间 (秒)</label>
          <input type="number" v-model="node.timeout" class="form-input" />
        </div>
        <div class="form-group">
          <label>依赖节点</label>
          <select v-model="node.dependencies" class="form-select" multiple>
            <option value="node1">数据源A</option>
            <option value="node2">ETL处理-用户数据</option>
          </select>
        </div>
      </div>
      <div class="form-actions">
        <button class="btn btn-secondary">添加节点</button>
        <button class="btn btn-danger">删除节点</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const node = reactive({
  name: '数据源A',
  type: 'dataSource',
  order: 1,
  retryCount: 3,
  timeout: 300,
  dependencies: []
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
  gap: 12px;
}

.orchestration-canvas {
  height: 350px;
  background: #f9fafb;
  border-radius: 8px;
  border: 2px dashed #d1d5db;
  display: flex;
  align-items: center;
  justify-content: center;
}

.canvas-placeholder {
  text-align: center;
  color: #9ca3af;
}

.placeholder-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.canvas-placeholder p {
  font-size: 14px;
  margin: 0;
}

.form-row {
  display: flex;
  gap: 24px;
  margin-bottom: 16px;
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

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 20px;
  padding-top: 16px;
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

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
}

.btn-secondary:hover {
  background: #e5e7eb;
}

.btn-danger {
  background: #dc2626;
  color: white;
}

.btn-danger:hover {
  background: #b91c1c;
}
</style>