<template>
  <div class="page-container">
    <div class="page-header">
      <h1>可视化ETL数据清洗</h1>
      <p>配置 ETL 清洗流程的运行方式、调度策略及输出目标</p>
    </div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">运行与调度绑定</span>
      </template>

      <el-form :model="form" label-width="100px" label-position="right" class="run-form">
        <el-form-item label="执行方式">
          <el-radio-group v-model="form.executionMode">
            <el-radio-button value="manual">手动运行</el-radio-button>
            <el-radio-button value="scheduled">绑定调度</el-radio-button>
          </el-radio-group>
        </el-form-item>

        <el-form-item v-if="form.executionMode === 'scheduled'" label="Cron 表达式">
          <el-input
            v-model="form.cronExpression"
            placeholder="0 30 2 * * *"
            class="cron-input"
          >
            <template #prepend>
              <el-icon><Clock /></el-icon>
            </template>
          </el-input>
          <span class="field-hint">5 段 Cron 格式：分 时 日 月 星期</span>
        </el-form-item>

        <el-form-item label="命名空间">
          <el-input v-model="form.namespace" placeholder="例如：清结算、用户标签" />
        </el-form-item>

        <el-form-item label="依赖任务">
          <el-select v-model="form.dependsOn" placeholder="选择前置任务（可选）" clearable class="w-full">
            <el-option
              v-for="task in availableTasks"
              :key="task.id"
              :label="`#${task.id} ${task.name}`"
              :value="task.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="输出目标库">
          <el-select v-model="form.targetDatabase" placeholder="选择目标数据库" class="w-full">
            <el-option value="warehouse" label="数据仓库 (MySQL)" />
            <el-option value="lake" label="数据湖 (HDFS)" />
            <el-option value="analytics" label="分析库 (ClickHouse)" />
            <el-option value="cache" label="缓存层 (Redis)" />
          </el-select>
        </el-form-item>

        <el-form-item label="版本控制">
          <el-checkbox v-model="form.versionControl">启用版本控制（保留最近 10 个版本）</el-checkbox>
        </el-form-item>

        <el-form-item>
          <div class="form-actions">
            <el-button type="primary" size="large" @click="handleExecute" :loading="executing">
              <el-icon><CaretRight /></el-icon>
              {{ executing ? '执行中…' : '执行' }}
            </el-button>
            <el-button size="large" @click="handleCancel" :disabled="!executing && !hasRun">
              取消
            </el-button>
          </div>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="hasRun" shadow="never" class="section-card">
      <template #header>
        <span class="card-title">任务执行进度</span>
      </template>
      <div class="progress-area">
        <div class="progress-info">
          <span class="progress-label">{{ progressInfo.stage }}</span>
          <span class="progress-percent">{{ progressInfo.percent }}%</span>
        </div>
        <el-progress
          :percentage="progressInfo.percent"
          :status="progressInfo.status"
          :stroke-width="12"
          :text-inside="false"
        />
        <div class="progress-detail">
          <span>开始时间：{{ progressInfo.startedAt }}</span>
          <span v-if="progressInfo.finishedAt">完成时间：{{ progressInfo.finishedAt }}</span>
          <span>耗时：{{ progressInfo.duration }}</span>
        </div>
      </div>
    </el-card>

    <el-card v-if="hasRun" shadow="never" class="section-card console-card">
      <template #header>
        <div class="console-header">
          <span class="card-title">执行日志</span>
          <el-button link size="small" @click="clearLogs">清空</el-button>
        </div>
      </template>
      <div class="console" ref="consoleRef">
        <div class="console-lines">
          <div v-for="(line, i) in consoleLines" :key="i" :class="['console-line', line.type]">
            <span class="console-time">{{ line.time }}</span>
            <span class="console-text">{{ line.text }}</span>
          </div>
          <div v-if="consoleLines.length === 0" class="console-empty">暂无日志输出…</div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, nextTick } from 'vue'
import { Clock, CaretRight } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const executing = ref(false)
const hasRun = ref(false)
const consoleRef = ref(null)

const form = reactive({
  executionMode: 'manual',
  cronExpression: '0 0 2 * * *',
  namespace: '',
  dependsOn: null,
  targetDatabase: 'warehouse',
  versionControl: false,
})

const availableTasks = [
  { id: 101, name: '数据源接入检查' },
  { id: 102, name: 'Schema 同步' },
  { id: 103, name: '全量数据抽取' },
  { id: 104, name: '增量日志解析' },
]

const progressInfo = reactive({
  stage: '就绪',
  percent: 0,
  status: '',
  startedAt: '',
  finishedAt: '',
  duration: '',
})

const consoleLines = ref([])

function addLog(text, type = 'info') {
  const now = new Date().toLocaleTimeString('zh-CN', { hour12: false })
  consoleLines.value.push({ time: now, text, type })
  nextTick(() => {
    if (consoleRef.value) {
      consoleRef.value.scrollTop = consoleRef.value.scrollHeight
    }
  })
}

function sleep(ms) { return new Promise(r => setTimeout(r, ms)) }

async function handleExecute() {
  if (executing.value) return
  executing.value = true
  hasRun.value = true

  const startedAt = new Date().toLocaleString('zh-CN', { hour12: false }).replace(/\//g, '-')
  Object.assign(progressInfo, {
    stage: '连接数据源…', percent: 0, status: '', startedAt, finishedAt: '', duration: '',
  })
  addLog('========== 开始执行 ETL 清洗任务 ==========', 'header')

  const modeLabel = form.executionMode === 'manual' ? '手动执行' : `绑定调度 (Cron: ${form.cronExpression})`
  addLog(`执行方式：${modeLabel}`)
  addLog(`命名空间：${form.namespace || '未指定'}`)
  addLog(`目标库：${form.targetDatabase}`)
  addLog(`版本控制：${form.versionControl ? '已启用' : '未启用'}`)

  const depTask = availableTasks.find(t => t.id === form.dependsOn)
  if (depTask) addLog(`依赖任务：${depTask.name}`)

  await sleep(600)
  Object.assign(progressInfo, { stage: '连接数据源…', percent: 10 })
  addLog('正在连接数据源 warehouse…')

  await sleep(800)
  Object.assign(progressInfo, { stage: '加载清洗规则…', percent: 25 })
  addLog('数据源连接成功 (延迟 12ms)')
  addLog('加载清洗规则模板 — 金融交易去重 [2 条规则]')

  await sleep(700)
  Object.assign(progressInfo, { stage: '执行去重校验…', percent: 45 })
  addLog('执行规则: deduplicate (key: trans_id)')

  await sleep(900)
  Object.assign(progressInfo, { stage: '执行字段裁剪…', percent: 65 })
  addLog('执行规则: trim (fields: amount, currency)')
  addLog('行数: 已处理 8,400 / 12,500')

  await sleep(800)
  Object.assign(progressInfo, { stage: '写入目标库…', percent: 85 })
  addLog(`写入目标库 ${form.targetDatabase} — write mode: append`)

  await sleep(700)
  const finishedAt = new Date().toLocaleString('zh-CN', { hour12: false }).replace(/\//g, '-')
  const totalMs = 4500 + Math.floor(Math.random() * 1000)
  Object.assign(progressInfo, {
    stage: '执行完成',
    percent: 100,
    status: 'success',
    finishedAt,
    duration: `${totalMs} ms`,
  })
  addLog(`写入完成 — 12,500 行已同步`, 'success')
  addLog('========== 任务执行成功 ==========', 'header')
  ElMessage.success('ETL 清洗任务执行完成')
  executing.value = false
}

function handleCancel() {
  if (executing.value) {
    addLog('⚠ 任务取消中…', 'warn')
    executing.value = false
    Object.assign(progressInfo, {
      stage: '已取消', status: 'exception', duration: '-',
    })
    ElMessage.warning('任务已取消')
    return
  }
  Object.assign(progressInfo, { stage: '就绪', percent: 0, status: '', startedAt: '', finishedAt: '', duration: '' })
  consoleLines.value = []
  hasRun.value = false
}

function clearLogs() {
  consoleLines.value = []
}
</script>

<style scoped>
.page-container {
  padding: 24px;
  min-height: calc(100vh - 56px);
  background: #f5f7fa;
}

.page-header h1 {
  font-size: 22px;
  font-weight: 600;
  margin: 0 0 4px;
  color: #1f2937;
}

.page-header p {
  font-size: 13px;
  color: #6b7280;
  margin: 0 0 20px;
}

.section-card {
  margin-bottom: 8px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  background: #ffffff;
  box-shadow: 0 1px 2px rgba(0,0,0,.03);
}

.section-card :deep(.el-card__header) {
  padding: 10px 16px;
  border-bottom: 1px solid #f3f4f6;
}

.section-card :deep(.el-card__body) {
  padding: 16px;
}

.card-title {
  font-size: 13px;
  font-weight: 600;
  color: #1f2937;
}

.run-form {
  max-width: 520px;
}

.run-form :deep(.el-form-item) {
  margin-bottom: 20px;
}

.run-form :deep(.el-form-item__label) {
  font-size: 13px;
  color: #374151;
  font-weight: 500;
}

.w-full { width: 100%; }

.cron-input :deep(.el-input-group__prepend) {
  background: #f9fafb;
}

.field-hint {
  display: block;
  font-size: 11px;
  color: #9ca3af;
  margin-top: 4px;
}

.form-actions {
  display: flex;
  gap: 12px;
}

.progress-area {
  padding: 4px 0;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.progress-label {
  font-size: 14px;
  font-weight: 500;
  color: #374151;
}

.progress-percent {
  font-size: 20px;
  font-weight: 700;
  color: #1677ff;
}

.progress-detail {
  display: flex;
  gap: 24px;
  margin-top: 12px;
  font-size: 12px;
  color: #9ca3af;
}

.console-card :deep(.el-card__body) {
  padding: 0;
}

.console-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.console {
  background: #1e1e1e;
  color: #d4d4d4;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.7;
  padding: 16px 20px;
  min-height: 120px;
  max-height: 400px;
  overflow-y: auto;
  border-radius: 0 0 8px 8px;
}

.console-lines {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.console-line {
  display: flex;
  gap: 12px;
}

.console-time {
  color: #6a9955;
  flex-shrink: 0;
}

.console-text {
  color: #d4d4d4;
}

.console-line.header {
  font-weight: 600;
}

.console-line.header .console-text {
  color: #569cd6;
}

.console-line.success .console-text {
  color: #4ec9b0;
}

.console-line.warn .console-text {
  color: #dcdcaa;
}

.console-line.error .console-text {
  color: #f44747;
}

.console-empty {
  color: #808080;
  font-style: italic;
}
</style>
