<template>
  <div class="page-container">
    <h1 class="page-title">清洗设计</h1>
    <p class="page-subtitle">可视化ETL数据清洗 - 样本数据预览与校验</p>

    <div class="card">
      <div class="card-header">
        <h3 class="card-title">样本数据预览</h3>
        <div class="preview-controls">
          <div class="control-group">
            <label>抽样方式</label>
            <select v-model="previewConfig.samplingMethod" class="form-control small">
              <option value="fixed">固定行数</option>
              <option value="percentage">按比例</option>
            </select>
          </div>
          <div class="control-group">
            <label>行数/比例</label>
            <input v-model="previewConfig.sampleSize" type="number" class="form-control small" />
          </div>
          <button class="btn btn-secondary">快照</button>
          <button class="btn btn-secondary">保存</button>
          <button class="btn btn-secondary">关闭</button>
          <button class="btn btn-primary">刷新预览</button>
        </div>
      </div>

      <div class="tabs">
        <button 
          v-for="tab in tabs" 
          :key="tab.id"
          :class="['tab', { active: activeTab === tab.id }]"
          @click="activeTab = tab.id"
        >
          {{ tab.name }} ({{ tab.count }})
        </button>
      </div>

      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">总记录数</div>
          <div class="stat-value">100</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">缺失值总数</div>
          <div class="stat-value">56</div>
        </div>
        <div class="stat-card danger">
          <div class="stat-label">异常值数量</div>
          <div class="stat-value">8</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">有效记录数</div>
          <div class="stat-value">94</div>
        </div>
      </div>

      <div class="preview-section">
        <h4>样本数据预览</h4>
        <div class="pagination">
          <button class="page-btn">&lt;</button>
          <button :class="['page-btn', { active: currentPage === 1 }]">1</button>
          <button :class="['page-btn', { active: currentPage === 2 }]">2</button>
          <button :class="['page-btn', { active: currentPage === 3 }]">3</button>
          <span>共3页</span>
          <button class="page-btn">&gt;</button>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>字段名</th>
              <th>数据类型</th>
              <th>缺失率</th>
              <th>异常值</th>
              <th>示例值</th>
              <th>类型转换建议</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(row, index) in sampleData" :key="index" :class="{ warning: row.hasWarning }">
              <td>{{ row.fieldName }}</td>
              <td>{{ row.dataType }}</td>
              <td>{{ row.missingRate }}</td>
              <td>{{ row.anomalyCount }}</td>
              <td>{{ row.sampleValue }}</td>
              <td>
                <span v-if="row.suggestion" class="suggestion-tag">{{ row.suggestion }}</span>
                <span v-else>-</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

const previewConfig = reactive({
  samplingMethod: 'fixed',
  sampleSize: 100
})

const activeTab = ref('original')

const tabs = [
  { id: 'original', name: '原始数据', count: '10,000,000行' },
  { id: 'deduplicated', name: '去重后', count: '9,500,000行' },
  { id: 'filled', name: '填充缺失值', count: '9,950,000行' },
  { id: 'transformed', name: '格式转换', count: '9,950,000行' }
]

const currentPage = ref(1)

const sampleData = ref([
  {
    fieldName: '用户ID',
    dataType: 'Integer',
    missingRate: '0.0%',
    anomalyCount: 0,
    sampleValue: '1001',
    suggestion: '',
    hasWarning: false
  },
  {
    fieldName: '用户姓名',
    dataType: 'String',
    missingRate: '0.0%',
    anomalyCount: 0,
    sampleValue: '1001',
    suggestion: '',
    hasWarning: false
  },
  {
    fieldName: '用户姓名',
    dataType: 'String',
    missingRate: '5.0%',
    anomalyCount: 1,
    sampleValue: '张三',
    suggestion: '建议转为String',
    hasWarning: true
  },
  {
    fieldName: '注册日期',
    dataType: 'Date',
    missingRate: '0.0%',
    anomalyCount: 0,
    sampleValue: '2023-01-15',
    suggestion: '',
    hasWarning: false
  },
  {
    fieldName: '注册日期',
    dataType: 'Float',
    missingRate: '0.0%',
    anomalyCount: 0,
    sampleValue: '2023-01-15',
    suggestion: '',
    hasWarning: false
  },
  {
    fieldName: '消费金额',
    dataType: 'Float',
    missingRate: '2.0%',
    anomalyCount: 3,
    sampleValue: '120.50',
    suggestion: '检查负数和单位',
    hasWarning: true
  }
])
</script>

<style scoped>
.page-container {
  padding: 24px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 8px;
}

.page-subtitle {
  font-size: 14px;
  color: #6b7280;
  margin-bottom: 24px;
}

.card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  padding: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 0;
}

.preview-controls {
  display: flex;
  gap: 12px;
  align-items: center;
}

.control-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.control-group label {
  font-size: 12px;
  color: #6b7280;
}

.form-control {
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 13px;
}

.form-control.small {
  width: 120px;
}

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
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

.tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 2px solid #e5e7eb;
}

.tab {
  padding: 10px 20px;
  background: transparent;
  border: none;
  border-bottom: 2px solid transparent;
  border-radius: 4px 4px 0 0;
  font-size: 14px;
  font-weight: 500;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.3s;
}

.tab.active {
  color: #2563eb;
  border-bottom-color: #2563eb;
  background: #eff6ff;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: #f9fafb;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
}

.stat-card.warning {
  background: #fffbeb;
}

.stat-card.warning .stat-value {
  color: #f59e0b;
}

.stat-card.danger {
  background: #fef2f2;
}

.stat-card.danger .stat-value {
  color: #ef4444;
}

.stat-card.success {
  background: #ecfdf5;
}

.stat-card.success .stat-value {
  color: #10b981;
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

.preview-section {
  margin-top: 24px;
}

.preview-section h4 {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 16px;
}

.pagination {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.page-btn {
  width: 32px;
  height: 32px;
  border: 1px solid #d1d5db;
  border-radius: 4px;
  background: white;
  cursor: pointer;
  font-size: 13px;
}

.page-btn.active {
  background: #2563eb;
  color: white;
  border-color: #2563eb;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #e5e7eb;
}

.data-table th {
  background: #f9fafb;
  font-weight: 600;
  color: #374151;
  font-size: 13px;
}

.data-table tr.warning {
  background: #fffbeb;
}

.suggestion-tag {
  background: #fef3c7;
  color: #d97706;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
}
</style>