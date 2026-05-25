<template>
  <div class="page-container">
    <div class="page-header">
      <h1>数据源绑定与联合</h1>
      <p>可视化分析 - 配置多数据源关联，进行联合分析</p>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>图表数据源配置</h2>
        <div class="card-actions">
          <button class="btn btn-primary">保存配置</button>
          <button class="btn btn-outline">取消</button>
        </div>
      </div>

      <div class="config-section">
        <h3>已选数据源</h3>
        <div class="data-source-list">
          <div class="data-source-item">
            <div class="source-icon"></div>
            <div class="source-info">
              <div class="source-name">清洗库: 用户行为日志 (cleaned_user_logs)</div>
              <div class="source-project">项目: 营销分析</div>
            </div>
            <div class="source-actions">
              <button class="action-btn">修改</button>
              <button class="action-btn">移除</button>
            </div>
          </div>
          <div class="data-source-item">
            <div class="source-icon"></div>
            <div class="source-info">
              <div class="source-name">调度产出: 广告投放汇总 (agg_ad_performance)</div>
              <div class="source-project">项目: 广告优化</div>
            </div>
            <div class="source-actions">
              <button class="action-btn">修改</button>
              <button class="action-btn">移除</button>
            </div>
          </div>
        </div>
      </div>

      <div class="config-section">
        <h3>联合配置</h3>
        <div class="form-grid">
          <div class="form-group">
            <label>关联类型</label>
            <select v-model="joinConfig.type" class="form-select">
              <option value="inner">INNER JOIN</option>
              <option value="left">LEFT JOIN</option>
              <option value="right">RIGHT JOIN</option>
              <option value="full">FULL OUTER JOIN</option>
            </select>
          </div>
          <div class="form-group">
            <label>关联键 (来自: cleaned_user_logs)</label>
            <select v-model="joinConfig.key1" class="form-select">
              <option value="user_id">user_id</option>
              <option value="session_id">session_id</option>
              <option value="device_id">device_id</option>
            </select>
          </div>
          <div class="form-group">
            <label>关联键 (来自: agg_ad_performance)</label>
            <select v-model="joinConfig.key2" class="form-select">
              <option value="user_id">user_id</option>
              <option value="campaign_id">campaign_id</option>
              <option value="ad_id">ad_id</option>
            </select>
          </div>
          <div class="form-group">
            <label>匹配方式</label>
            <select v-model="joinConfig.match" class="form-select">
              <option value="exact">精确匹配</option>
              <option value="fuzzy">模糊匹配</option>
              <option value="range">范围匹配</option>
            </select>
          </div>
        </div>
      </div>

      <div class="config-section">
        <h3>过滤条件</h3>
        <div class="filter-list">
          <div class="filter-row">
            <select v-model="filters[0].field" class="form-select filter-select">
              <option value="cleaned_user_logs.user_id">cleaned_user_logs.user_id</option>
              <option value="cleaned_user_logs.timestamp">cleaned_user_logs.timestamp</option>
            </select>
            <select v-model="filters[0].operator" class="form-select operator-select">
              <option value="=">=</option>
              <option value=">">&gt;</option>
              <option value="<">&lt;</option>
            </select>
            <select v-model="filters[0].value" class="form-select filter-select">
              <option value="agg_ad_performance.user_id">agg_ad_performance.user_id</option>
            </select>
            <button class="remove-btn">删除</button>
          </div>
          <div class="filter-row">
            <select v-model="filters[1].field" class="form-select filter-select">
              <option value="agg_ad_performance.user_id">agg_ad_performance.user_id</option>
              <option value="agg_ad_performance.campaign_id">agg_ad_performance.campaign_id</option>
            </select>
            <select v-model="filters[1].operator" class="form-select operator-select">
              <option value="IN">IN</option>
              <option value="=">=</option>
            </select>
            <input type="text" v-model="filters[1].value" class="form-input value-input" placeholder="输入值，如'campaign_101,campaign_102'" />
            <button class="remove-btn">删除</button>
          </div>
        </div>
        <button class="btn btn-outline add-filter-btn">添加过滤条件</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const joinConfig = reactive({
  type: 'inner',
  key1: 'user_id',
  key2: 'user_id',
  match: 'exact'
})

const filters = reactive([
  { field: 'cleaned_user_logs.user_id', operator: '=', value: 'agg_ad_performance.user_id' },
  { field: 'agg_ad_performance.user_id', operator: 'IN', value: '' }
])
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
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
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

.config-section {
  margin-bottom: 24px;
}

.config-section:last-child {
  margin-bottom: 0;
}

.config-section h3 {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 16px 0;
}

.data-source-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.data-source-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #f9fafb;
  border-radius: 8px;
}

.source-icon {
  width: 40px;
  height: 40px;
  background: #dbeafe;
  border-radius: 8px;
}

.source-info {
  flex: 1;
}

.source-name {
  font-size: 14px;
  font-weight: 500;
  color: #1f2937;
  margin-bottom: 4px;
}

.source-project {
  font-size: 12px;
  color: #6b7280;
}

.source-actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  padding: 6px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  font-size: 12px;
  background: white;
  cursor: pointer;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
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

.form-select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  background: white;
}

.form-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
}

.filter-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.filter-row {
  display: flex;
  gap: 12px;
  align-items: center;
}

.filter-select {
  flex: 2;
}

.operator-select {
  width: 80px;
}

.value-input {
  flex: 2;
}

.remove-btn {
  padding: 10px 12px;
  background: #fee2e2;
  color: #b91c1c;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
}

.add-filter-btn {
  margin-top: 12px;
  padding: 8px 16px;
}
</style>