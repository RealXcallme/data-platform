<template>
  <div class="page-container">
    <h1 class="page-title">清洗模板快速应用</h1>
    <p class="page-subtitle">选择预置模板，快速应用数据清洗规则</p>

    <div class="card">
      <h3 class="card-title">应用模板</h3>
      <div class="form-group">
        <label>模板名称</label>
        <select v-model="form.templateName" class="form-control">
          <option value="">请选择模板</option>
          <option value="financial">金融交易数据清洗</option>
          <option value="user">用户行为数据清洗</option>
          <option value="log">日志数据清洗</option>
        </select>
      </div>

      <div class="form-group">
        <label>源数据文件/表</label>
        <input v-model="form.sourceData" type="text" class="form-control" placeholder="选择或输入源数据标识" />
      </div>

      <div class="form-group">
        <label>目标数据表</label>
        <input v-model="form.targetTable" type="text" class="form-control" placeholder="请输入目标表名" />
      </div>

      <div class="form-actions">
        <button class="btn btn-secondary">加载模板</button>
        <button class="btn btn-primary">应用并生成</button>
      </div>
    </div>

    <div class="card">
      <h3 class="card-title">字段映射与规则配置</h3>
      <p class="card-description">以下是"金融交易数据清洗"模板的字段映射与规则配置，请根据您的源数据进行调整。</p>

      <div class="hint-box">
        <span class="hint-icon">提示:</span>
        <span>源数据中缺少模板必需的"交易日期"字段。您可以选择跳过此规则，或中断流程并提供修复建议。</span>
      </div>

      <table class="data-table">
        <thead>
          <tr>
            <th>字段映射</th>
            <th>去重键</th>
            <th>时间格式</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(item, index) in fieldMappings" :key="index">
            <td>
              <span class="mapping-text">{{ item.source }}</span>
              <span class="mapping-arrow">-></span>
              <span class="mapping-text">{{ item.target }}</span>
            </td>
            <td>
              <select :value="item.dedupKey" class="form-control small">
                <option :value="false">否</option>
                <option :value="true">是</option>
              </select>
            </td>
            <td>{{ item.dateFormat || 'N/A' }}</td>
            <td>
              <button class="btn btn-link">编辑规则</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'

const form = reactive({
  templateName: '',
  sourceData: '',
  targetTable: ''
})

const fieldMappings = ref([
  { source: '源字段1 (e.g., TX_C)', target: '目标字段1 (e.g., Tx_C)', dedupKey: false, dateFormat: 'YYYY-MM-DD' },
  { source: '源字段2 (e.g., AMO)', target: '目标字段2 (e.g., Amt)', dedupKey: false, dateFormat: 'N/A' },
  { source: '源字段3 (e.g., AMO)', target: '目标字段3 (e.g., Amt)', dedupKey: true, dateFormat: 'N/A' }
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
  margin-bottom: 24px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 20px;
}

.card-description {
  font-size: 14px;
  color: #6b7280;
  margin-bottom: 16px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  margin-bottom: 8px;
}

.form-control {
  width: 100%;
  max-width: 400px;
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.3s;
}

.form-control.small {
  max-width: 80px;
}

.form-control:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.form-actions {
  display: flex;
  gap: 12px;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  font-size: 14px;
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

.btn-link {
  background: none;
  color: #2563eb;
  padding: 6px 12px;
  font-size: 13px;
}

.hint-box {
  background: #fffbeb;
  border: 1px solid #fef3c7;
  border-radius: 6px;
  padding: 12px 16px;
  margin-bottom: 16px;
  display: flex;
  gap: 8px;
}

.hint-icon {
  color: #f59e0b;
  font-weight: 600;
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

.mapping-text {
  font-family: monospace;
  font-size: 13px;
}

.mapping-arrow {
  margin: 0 8px;
  color: #9ca3af;
}
</style>