<template>
  <div class="page-container">
    <div class="page-header">
      <h1>动态下钻与联动</h1>
      <p>大数据协同管理软件V1.0 - 交互式数据分析与探索</p>
    </div>

    <div class="breadcrumb">
      <a href="#">可视化分析</a>
      <span>></span>
      <a href="#">仪表盘列表</a>
      <span>></span>
      <span class="current">动态下钻与联动</span>
    </div>

    <div class="config-bar">
      <div class="config-group">
        <label>数据集</label>
        <select v-model="config.dataset" class="form-select">
          <option value="sales_2023">销售数据_2023</option>
          <option value="user_behavior">用户行为数据</option>
        </select>
      </div>
      <div class="config-group">
        <label>交互模式</label>
        <select v-model="config.interaction" class="form-select">
          <option value="view">查看模式</option>
          <option value="edit">编辑模式</option>
        </select>
      </div>
      <div class="config-group">
        <label>图表联动</label>
        <select v-model="config.linkage" class="form-select">
          <option value="enabled">启用</option>
          <option value="disabled">禁用</option>
        </select>
      </div>
      <div class="config-actions">
        <button class="btn btn-primary">应用设置</button>
        <button class="btn btn-outline">重置</button>
      </div>
    </div>

    <div class="charts-grid">
      <div class="chart-card">
        <div class="chart-header">
          <h3>区域销售概览 (点击钻取)</h3>
        </div>
        <div class="chart-body">
          <div class="chart-title">区域销售总览</div>
          <div class="chart-placeholder">图表占位符...</div>
        </div>
        <div class="chart-footer">
          <div class="pagination">
            <span>模拟分页</span>
            <span class="page-info">1/3</span>
          </div>
        </div>
        <div class="drilldown-info">
          <span>当前层级: 区域 > 省份</span>
          <button class="drill-btn">上一层</button>
          <button class="drill-btn">下一层</button>
          <span>共3页</span>
        </div>
      </div>

      <div class="chart-card">
        <div class="chart-header">
          <h3>产品销量趋势 (联动过滤)</h3>
        </div>
        <div class="chart-body">
          <div class="chart-title">产品销量趋势</div>
          <div class="chart-placeholder">图表占位符...</div>
        </div>
        <div class="chart-footer">
          <div class="pagination">
            <span>模拟分页</span>
            <span class="page-info">1/3</span>
          </div>
        </div>
      </div>

      <div class="chart-card full-width">
        <div class="chart-header">
          <h3>热门产品排名 (联动过滤)</h3>
        </div>
        <div class="chart-body">
          <div class="chart-title">热门产品排名</div>
          <div class="chart-placeholder wide">图表占位符...</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const config = reactive({
  dataset: 'sales_2023',
  interaction: 'view',
  linkage: 'enabled'
})
</script>

<style scoped>
.page-container {
  padding: 24px;
  min-height: calc(100vh - 60px);
  background: #f5f7fa;
}

.page-header {
  margin-bottom: 16px;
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

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
  font-size: 13px;
  color: #6b7280;
}

.breadcrumb a {
  color: #2563eb;
  text-decoration: none;
}

.breadcrumb .current {
  color: #1f2937;
  font-weight: 500;
}

.config-bar {
  display: flex;
  align-items: center;
  gap: 24px;
  background: white;
  padding: 16px 24px;
  border-radius: 8px;
  margin-bottom: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.config-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

.config-group label {
  font-size: 14px;
  font-weight: 500;
  color: #374151;
}

.form-select {
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  background: white;
}

.config-actions {
  margin-left: auto;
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

.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.chart-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.chart-card.full-width {
  grid-column: span 2;
}

.chart-header {
  padding: 16px 20px;
  border-bottom: 1px solid #f3f4f6;
}

.chart-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.chart-body {
  padding: 20px;
}

.chart-title {
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 16px;
}

.chart-placeholder {
  height: 180px;
  background: #f9fafb;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  font-size: 14px;
}

.chart-placeholder.wide {
  height: 150px;
}

.chart-footer {
  padding: 12px 20px;
  border-top: 1px solid #f3f4f6;
}

.pagination {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #6b7280;
}

.page-info {
  font-weight: 500;
  color: #2563eb;
}

.drilldown-info {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 12px 20px;
  background: #f9fafb;
  font-size: 13px;
  color: #6b7280;
}

.drill-btn {
  padding: 4px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  background: white;
  font-size: 12px;
  cursor: pointer;
}
</style>