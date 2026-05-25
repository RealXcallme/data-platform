<template>
  <div class="page-container">
    <div class="page-header">
      <h1>可视化分析</h1>
      <p>大数据协同管理软件V1.0 - 交互式数据分析与看板配置</p>
    </div>

    <div class="section-card">
      <h2>实时刷新与缓存策略</h2>
      <div class="strategy-grid">
        <div class="strategy-card">
          <h3>全局看板设置</h3>
          <div class="setting-item">
            <label>全局刷新间隔 (秒)</label>
            <div class="slider-container">
              <input type="range" v-model="globalSettings.refreshInterval" min="10" max="300" step="10" class="slider" />
              <span class="slider-value">{{ globalSettings.refreshInterval }}</span>
            </div>
          </div>
          <div class="setting-item">
            <label>全局缓存失效时间 (分钟)</label>
            <input type="number" v-model="globalSettings.cacheExpire" class="form-input" />
          </div>
          <div class="setting-item toggle-item">
            <label>启用全局缓存</label>
            <label class="toggle-switch">
              <input type="checkbox" v-model="globalSettings.enableCache" />
              <span class="slider"></span>
            </label>
          </div>
        </div>

        <div class="strategy-card">
          <h3>图表特定设置</h3>
          <div class="setting-item">
            <label>选择图表</label>
            <select v-model="chartSettings.chart" class="form-select">
              <option value="sales_trend">今日销售趋势图</option>
              <option value="user_activity">用户活跃度图</option>
              <option value="conversion_rate">转化率漏斗图</option>
            </select>
          </div>
          <div class="setting-item">
            <label>图表刷新间隔 (秒)</label>
            <div class="slider-container">
              <input type="range" v-model="chartSettings.refreshInterval" min="5" max="120" step="5" class="slider" />
              <span class="slider-value">{{ chartSettings.refreshInterval }}</span>
            </div>
          </div>
          <div class="setting-item">
            <label>图表缓存失效时间 (分钟)</label>
            <input type="number" v-model="chartSettings.cacheExpire" class="form-input" />
          </div>
          <div class="setting-item toggle-item">
            <label>覆盖全局设置</label>
            <label class="toggle-switch">
              <input type="checkbox" v-model="chartSettings.overrideGlobal" />
              <span class="slider"></span>
            </label>
          </div>
        </div>
      </div>

      <div class="stats-section">
        <h3>高频查询统计</h3>
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-label">命中率</div>
            <div class="stat-value highlight-green">85.2%</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">平均耗时 (ms)</div>
            <div class="stat-value highlight-blue">150</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">总查询次数</div>
            <div class="stat-value">12,847</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">缓存命中次数</div>
            <div class="stat-value">10,958</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const globalSettings = reactive({
  refreshInterval: 60,
  cacheExpire: 5,
  enableCache: true
})

const chartSettings = reactive({
  chart: 'sales_trend',
  refreshInterval: 30,
  cacheExpire: 2,
  overrideGlobal: false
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
}

.section-card h2 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 20px 0;
}

.strategy-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.strategy-card {
  background: #f9fafb;
  border-radius: 8px;
  padding: 20px;
}

.strategy-card h3 {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 16px 0;
}

.setting-item {
  margin-bottom: 16px;
}

.setting-item:last-child {
  margin-bottom: 0;
}

.setting-item label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #4b5563;
  margin-bottom: 8px;
}

.toggle-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.toggle-item label:first-child {
  margin-bottom: 0;
}

.slider-container {
  display: flex;
  align-items: center;
  gap: 12px;
}

.slider {
  flex: 1;
  height: 6px;
  background: #e5e7eb;
  border-radius: 3px;
  appearance: none;
  cursor: pointer;
}

.slider::-webkit-slider-thumb {
  appearance: none;
  width: 18px;
  height: 18px;
  background: #2563eb;
  border-radius: 50%;
  cursor: pointer;
}

.slider-value {
  width: 40px;
  text-align: right;
  font-size: 14px;
  font-weight: 600;
  color: #2563eb;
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

.toggle-switch {
  position: relative;
  display: inline-block;
  width: 48px;
  height: 26px;
}

.toggle-switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-switch .slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: #e5e7eb;
  transition: 0.3s;
  border-radius: 26px;
}

.toggle-switch .slider:before {
  position: absolute;
  content: "";
  height: 20px;
  width: 20px;
  left: 3px;
  bottom: 3px;
  background: white;
  transition: 0.3s;
  border-radius: 50%;
}

.toggle-switch input:checked + .slider {
  background: #2563eb;
}

.toggle-switch input:checked + .slider:before {
  transform: translateX(22px);
}

.stats-section {
  padding-top: 20px;
  border-top: 1px solid #e5e7eb;
}

.stats-section h3 {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 16px 0;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-card {
  background: #f9fafb;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
}

.stat-label {
  font-size: 12px;
  color: #6b7280;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #1f2937;
}

.stat-value.highlight-green {
  color: #10b981;
}

.stat-value.highlight-blue {
  color: #2563eb;
}
</style>