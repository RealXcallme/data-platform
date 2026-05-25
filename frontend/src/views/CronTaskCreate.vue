<template>
  <div class="page-container">
    <div class="page-header">
      <h1>Cron 定时任务创建</h1>
      <p>调度中心 > 新建任务 - 配置您的定时数据处理任务</p>
    </div>

    <div class="form-card">
      <div class="form-row">
        <div class="form-group">
          <label class="required">任务名称</label>
          <input type="text" v-model="form.taskName" class="form-input" placeholder="请输入任务名称" />
        </div>
        <div class="form-group">
          <label class="required">Cron表达式</label>
          <input type="text" v-model="form.cronExpression" class="form-input" placeholder="如: 0 30 2 * * ?" />
          <span class="hint">参考格式: 秒 分 时 日 月 周</span>
        </div>
      </div>

      <div class="form-row">
        <div class="form-group">
          <label>时区</label>
          <select v-model="form.timezone" class="form-select">
            <option value="Asia/Shanghai">中国标准时间 (Asia/Shanghai)</option>
            <option value="UTC">UTC</option>
          </select>
        </div>
        <div class="form-group">
          <label>起止时间</label>
          <div class="date-range">
            <input type="text" v-model="form.startTime" class="form-input date-input" placeholder="yyyy/mm/dd --:--" />
            <span class="range-separator">至</span>
            <input type="text" v-model="form.endTime" class="form-input date-input" placeholder="yyyy/mm/dd --:--" />
          </div>
        </div>
      </div>

      <div class="form-row">
        <div class="form-group">
          <label>超时阈值 (分钟)</label>
          <input type="number" v-model="form.timeout" class="form-input" />
          <span class="hint">任务超过此时间将视为超时。</span>
        </div>
        <div class="form-group">
          <label>执行器/脚本</label>
          <select v-model="form.executor" class="form-select">
            <option value="etl_user_profile">ETL-用户画像清洗 (etl_user_profile)</option>
            <option value="etl_order_sync">ETL-订单数据同步 (etl_order_sync)</option>
            <option value="etl_report_generation">ETL-报表生成 (etl_report_generation)</option>
          </select>
        </div>
      </div>

      <div class="form-row">
        <div class="form-group">
          <label>绑定ETL流程</label>
          <select v-model="form.etlFlow" class="form-select">
            <option value="">-- 无 --</option>
            <option value="flow1">用户数据清洗流程</option>
            <option value="flow2">订单数据同步流程</option>
          </select>
          <span class="hint">可选择一个ETL流程与此定时任务绑定。</span>
        </div>
        <div class="form-group">
          <label>并发策略</label>
          <select v-model="form.concurrency" class="form-select">
            <option value="allow">允许并发执行</option>
            <option value="deny">禁止并发执行</option>
            <option value="replace">替换正在执行的任务</option>
          </select>
        </div>
      </div>

      <div class="form-row">
        <div class="form-group">
          <label>错过执行补偿</label>
          <select v-model="form.missStrategy" class="form-select">
            <option value="ignore">忽略</option>
            <option value="execute">立即执行</option>
            <option value="delay">延迟执行</option>
          </select>
        </div>
        <div class="form-group"></div>
      </div>

      <div class="preview-section">
        <h3>未来触发时间预览</h3>
        <div class="preview-list">
          <div v-for="(time, index) in previewTimes" :key="index" class="preview-item">
            {{ time }}
          </div>
        </div>
      </div>

      <div class="form-row">
        <div class="form-group full-width">
          <label>附加参数 (JSON格式)</label>
          <textarea v-model="form.params" class="form-textarea" placeholder="{}"></textarea>
        </div>
      </div>

      <div class="form-actions">
        <button class="btn btn-secondary">取消</button>
        <button class="btn btn-primary">创建任务</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

const form = reactive({
  taskName: '每日用户活跃度统计',
  cronExpression: '0 30 2 * * ?',
  timezone: 'Asia/Shanghai',
  startTime: '',
  endTime: '',
  timeout: 60,
  executor: 'etl_user_profile',
  etlFlow: '',
  concurrency: 'allow',
  missStrategy: 'ignore',
  params: '{}'
})

const previewTimes = [
  '2025/11/9 04:03:00',
  '2025/11/9 05:54:00',
  '2025/11/9 12:22:00',
  '2025/11/9 14:27:00',
  '2025/11/9 18:55:00'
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

.form-card {
  background: white;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.form-row {
  display: flex;
  gap: 24px;
  margin-bottom: 20px;
}

.form-group {
  flex: 1;
}

.form-group.full-width {
  flex: 2;
}

.form-group label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  margin-bottom: 8px;
}

.form-group label.required::after {
  content: '*';
  color: #ef4444;
  margin-left: 4px;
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

.date-range {
  display: flex;
  align-items: center;
  gap: 12px;
}

.date-input {
  flex: 1;
}

.range-separator {
  color: #6b7280;
  font-size: 14px;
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

.form-textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  min-height: 100px;
  resize: vertical;
  font-family: monospace;
}

.form-textarea:focus {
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

.preview-section {
  margin-bottom: 20px;
}

.preview-section h3 {
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  margin: 0 0 12px 0;
}

.preview-list {
  background: #f9fafb;
  border-radius: 6px;
  padding: 12px;
}

.preview-item {
  font-size: 13px;
  color: #6b7280;
  padding: 4px 0;
  font-family: monospace;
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

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
}

.btn-secondary:hover {
  background: #e5e7eb;
}
</style>