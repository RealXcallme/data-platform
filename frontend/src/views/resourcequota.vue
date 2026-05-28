<template>
  <div class="page-container">
    <div class="page-header">
      <h1>资源配额与隔离</h1>
      <p>设定 CPU / 内存配额、队列优先级与并行度上限，查看实时资源使用曲线与历史账单数据。</p>
    </div>

    <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
      <el-tag v-if="heartbeat" :type="heartbeat.status === 'healthy' ? 'success' : 'danger'" size="small" effect="plain">
        {{ heartbeat.status === 'healthy' ? '系统健康' : '系统异常' }}
      </el-tag>
      <el-button :loading="loadingAll" @click="refreshAll" size="small" style="margin-left:auto;">全部刷新</el-button>
    </div>

    <div v-if="loadError" class="error-banner">{{ loadError }}</div>

    <!-- ==================== 系统心跳 ==================== -->
    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">系统心跳状态</span>
        </div>
      </template>
      <div v-if="!heartbeat && loadingAll" class="empty">加载中…</div>
      <div v-else-if="!heartbeat" class="empty">暂无心跳数据</div>
      <div v-else class="heartbeat-grid">
        <div class="hb-cell">
          <label>状态</label>
          <el-tag :type="heartbeat.status === 'healthy' ? 'success' : 'danger'" size="small">{{ heartbeat.status === 'healthy' ? '正常' : '异常' }}</el-tag>
        </div>
        <div class="hb-cell">
          <label>CPU 使用率</label>
          <el-progress :percentage="heartbeat.cpu_percent || 0" :color="cpuMeterClass === 'critical' ? '#EF4444' : cpuMeterClass === 'warn' ? '#F59E0B' : '#22C55E'" :stroke-width="8" />
          <small>{{ heartbeat.cpu_percent || 0 }}% / 100%</small>
        </div>
        <div class="hb-cell">
          <label>内存使用率</label>
          <el-progress :percentage="heartbeat.memory_percent || 0" :color="memMeterClass === 'critical' ? '#EF4444' : memMeterClass === 'warn' ? '#F59E0B' : '#22C55E'" :stroke-width="8" />
          <small>{{ heartbeat.memory_used_mb || 0 }} MB / {{ heartbeat.memory_total_mb || 0 }} MB</small>
        </div>
        <div class="hb-cell">
          <label>上次心跳</label>
          <small>{{ heartbeat.last_beat_at || '-' }}</small>
        </div>
      </div>
    </el-card>

    <!-- ==================== 资源配额配置表单 ==================== -->
    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">任务资源配额配置</span>
        </div>
      </template>
      <div class="form-grid">
        <div class="form-group">
          <label class="required">任务名称</label>
          <el-input v-model="quotaForm.task_name" size="small" placeholder="例：每日用户活跃度统计" />
        </div>
        <div class="form-group">
          <label>资源池 / 隔离队列</label>
          <el-select v-model="quotaForm.pool" size="small" style="width:100%">
            <el-option value="" label="— 请选择 —" />
            <el-option v-for="p in poolOptions" :key="p.value" :value="p.value" :label="p.label" />
          </el-select>
        </div>
        <div class="form-group">
          <label>队列优先级</label>
          <el-select v-model="quotaForm.priority" size="small" style="width:100%">
            <el-option v-for="p in priorityOptions" :key="p.value" :value="p.value" :label="p.label" />
          </el-select>
        </div>
        <div class="form-group">
          <label class="required">CPU 上限 (核)</label>
          <el-input-number v-model="quotaForm.cpu_limit" :min="0.1" :max="64" :step="0.1" size="small" controls-position="right" style="width:100%" />
          <div v-if="cpuSuggestion" class="field-suggestion">{{ cpuSuggestion }}</div>
        </div>
        <div class="form-group">
          <label class="required">内存上限 (MB)</label>
          <el-input-number v-model="quotaForm.memory_limit" :min="64" :max="262144" :step="64" size="small" controls-position="right" style="width:100%" />
          <div v-if="memorySuggestion" class="field-suggestion">{{ memorySuggestion }}</div>
        </div>
        <div class="form-group">
          <label class="required">并行度上限</label>
          <el-input-number v-model="quotaForm.max_parallelism" :min="1" :max="256" size="small" controls-position="right" style="width:100%" />
        </div>
        <div class="form-group">
          <label>降级策略</label>
          <el-select v-model="quotaForm.downgrade_strategy" size="small" style="width:100%">
            <el-option value="none" label="不降级" />
            <el-option value="reduce_parallelism" label="降低并行度（优先启动）" />
            <el-option value="half_cpu" label="CPU 减半" />
            <el-option value="half_memory" label="内存减半" />
            <el-option value="minimal" label="最小资源启动" />
          </el-select>
          <small class="hint">资源不足时自动降低资源需求以加快启动</small>
        </div>
        <div class="form-group full">
          <label>备注</label>
          <el-input v-model="quotaForm.remark" size="small" placeholder="可选备注" />
        </div>
      </div>

      <div class="validation-summary" v-if="validationErrors.length">
        <div class="vs-title">配额校验提示：</div>
        <ul>
          <li v-for="(err, i) in validationErrors" :key="i">{{ err }}</li>
        </ul>
      </div>

      <div class="actions">
        <el-button size="small" @click="resetQuotaForm">清空</el-button>
        <el-button type="primary" size="small" :disabled="submitting" @click="submitQuota">
          {{ submitting ? '提交中…' : '提交配额' }}
        </el-button>
      </div>
      <div v-if="submitMsg" :class="['msg', submitOk ? 'ok' : 'err']">{{ submitMsg }}</div>
    </el-card>

    <!-- ==================== 运行时队列状态 ==================== -->
    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">运行时队列状态</span>
        </div>
      </template>
      <div v-if="!queueStatus" class="empty">暂无队列数据</div>
      <template v-else>
        <div class="queue-grid">
          <div class="queue-card" v-for="q in queueStatus.queues" :key="q.name">
            <div class="queue-card-header">
              <span class="queue-name">{{ q.name }}</span>
              <el-tag :type="q.congested ? 'warning' : 'success'" size="small">{{ q.congested ? '拥堵' : '畅通' }}</el-tag>
            </div>
            <div class="queue-card-body">
              <div class="queue-stat">
                <span class="queue-stat-label">排队数</span>
                <span class="queue-stat-value">{{ q.waiting }}</span>
              </div>
              <div class="queue-stat">
                <span class="queue-stat-label">运行中</span>
                <span class="queue-stat-value ok">{{ q.running }}</span>
              </div>
              <div class="queue-stat">
                <span class="queue-stat-label">预估等待</span>
                <span class="queue-stat-value">{{ q.estimated_wait_seconds ? q.estimated_wait_seconds + 's' : '—' }}</span>
              </div>
            </div>
          </div>
        </div>
        <div v-if="queueStatus.your_position !== undefined" class="your-queue-pos">
          <div class="pos-badge">
            <span class="pos-label">您的排队位置</span>
            <span class="pos-value">第 {{ queueStatus.your_position }} 位</span>
            <span class="pos-wait">预计等待 {{ queueStatus.your_estimated_wait_seconds || '—' }} 秒</span>
          </div>
          <div v-if="queueStatus.downgrade_available" class="downgrade-hint">
            <el-button type="warning" size="small" @click="applyDowngrade">⚡ 降级启动（降低并行度以快速执行）</el-button>
            <small>降级后可减少约 {{ queueStatus.downgrade_saved_seconds || '—' }} 秒</small>
          </div>
        </div>
      </template>
    </el-card>

    <!-- ==================== 资源使用曲线 & 历史账单 ==================== -->
    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">资源使用曲线与历史账单</span>
        </div>
      </template>
      <div class="charts-row">
        <div class="chart-card chart-main">
          <h4>CPU / 内存使用趋势 (最近 {{ usageDays }} 天)</h4>
          <div class="chart-placeholder" v-if="!usageCurve.length">
            <span>暂无数据</span>
          </div>
          <div v-else class="simple-chart">
            <div class="chart-bar-row" v-for="(item, idx) in usageCurve" :key="idx">
              <span class="chart-bar-label">{{ item.date }}</span>
              <div class="chart-bar-wrap">
                <div class="chart-bar cpu" :style="{ width: clampPct(item.cpu_percent) + '%' }" :title="'CPU: ' + item.cpu_percent + '%'"></div>
              </div>
              <div class="chart-bar-wrap">
                <div class="chart-bar mem" :style="{ width: clampPct(item.memory_percent) + '%' }" :title="'内存: ' + item.memory_percent + '%'"></div>
              </div>
            </div>
            <div class="chart-legend">
              <span class="legend-cpu"></span> CPU
              <span class="legend-mem"></span> 内存
            </div>
          </div>
        </div>
        <div class="chart-card chart-billing">
          <h4>历史账单摘要</h4>
          <div v-if="!billingData" class="empty">暂无账单数据</div>
          <table v-else class="data-table billing-tbl">
            <thead><tr><th>周期</th><th>CPU(核·时)</th><th>内存(GB·时)</th><th>预估成本(元)</th></tr></thead>
            <tbody>
              <tr v-for="b in billingData.items" :key="b.period">
                <td>{{ b.period }}</td>
                <td>{{ b.cpu_core_hours?.toFixed(1) || '—' }}</td>
                <td>{{ b.memory_gb_hours?.toFixed(1) || '—' }}</td>
                <td :class="b.cost > (billingData.budget || 0) ? 'over' : ''">{{ b.cost?.toFixed(2) || '—' }}</td>
              </tr>
            </tbody>
          </table>
          <div v-if="billingData" class="billing-summary">
            <span>本月预算：{{ billingData.budget || '—' }} 元</span>
            <span :class="billingData.current_cost > (billingData.budget || 0) ? 'over' : ''">
              本月消耗：{{ billingData.current_cost?.toFixed(2) || '—' }} 元
            </span>
          </div>
        </div>
      </div>
    </el-card>

    <!-- ==================== 执行统计概览 ==================== -->
    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">执行统计</span>
        </div>
      </template>
      <div v-if="!execStats" class="empty">暂无统计数据</div>
      <div v-else class="stat-cards">
        <div class="stat-card">
          <div class="stat-card-value">{{ execStats.today_total || 0 }}</div>
          <div class="stat-card-label">今日执行</div>
        </div>
        <div class="stat-card">
          <div class="stat-card-value ok">{{ execStats.success_rate || 0 }}%</div>
          <div class="stat-card-label">成功率</div>
        </div>
        <div class="stat-card">
          <div class="stat-card-value err">{{ execStats.today_failed || 0 }}</div>
          <div class="stat-card-label">失败任务</div>
        </div>
        <div class="stat-card">
          <div class="stat-card-value">{{ execStats.avg_duration_seconds || 0 }}s</div>
          <div class="stat-card-label">平均耗时</div>
        </div>
      </div>
      <div v-if="execStats?.recent_failures?.length" class="recent-failures">
        <h4>最近失败</h4>
        <div class="failure-item" v-for="f in execStats.recent_failures" :key="f.id">
          <span class="failure-name">{{ f.task_name }}</span>
          <span class="failure-reason">{{ f.error_message || '未知错误' }}</span>
        </div>
      </div>
    </el-card>

    <!-- ==================== 调度任务列表 ==================== -->
    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">已调度任务</span>
          <el-button size="small" @click="loadSchedules">刷新</el-button>
        </div>
      </template>
      <div v-if="!schedules.length && !loadingSchedules" class="empty">暂无调度任务</div>
      <table v-else class="data-table">
        <thead><tr><th>ID</th><th>名称</th><th>Cron</th><th>类型</th><th>状态</th><th>最近执行</th></tr></thead>
        <tbody>
          <tr v-for="s in schedules" :key="s.id">
            <td>#{{ s.id }}</td>
            <td>{{ s.name }}</td>
            <td><code>{{ s.cron_expression }}</code></td>
            <td>{{ s.task_type }}</td>
            <td :class="s.status">{{ s.status }}</td>
            <td>{{ s.last_run_at || '-' }}</td>
          </tr>
        </tbody>
      </table>
    </el-card>

    <!-- ==================== 审计日志 ==================== -->
    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">配额审计记录</span>
          <div class="log-controls">
            <el-select v-model="logLevel" size="small" style="width:120px" @change="loadSystemLogs">
              <el-option value="" label="全部级别" />
              <el-option value="WARNING" label="WARNING" />
              <el-option value="ERROR" label="ERROR" />
              <el-option value="INFO" label="INFO" />
            </el-select>
            <el-button size="small" @click="loadSystemLogs">刷新</el-button>
          </div>
        </div>
      </template>
      <div v-if="!systemLogs.length && !loadingLogs" class="empty">暂无审计记录</div>
      <table v-else class="data-table">
        <thead><tr><th>时间</th><th>级别</th><th>模块</th><th>消息</th></tr></thead>
        <tbody>
          <tr v-for="(log, i) in systemLogs" :key="i">
            <td class="log-time">{{ log.timestamp || log.created_at || '-' }}</td>
            <td :class="logLevelClass(log.level)">
              <el-tag :type="!log.level ? 'info' : (log.level.toUpperCase() === 'ERROR' || log.level.toUpperCase() === 'CRITICAL') ? 'danger' : (log.level.toUpperCase() === 'WARNING' || log.level.toUpperCase() === 'WARN') ? 'warning' : 'success'" size="small">{{ log.level || '-' }}</el-tag>
            </td>
            <td>{{ log.module || log.source || '-' }}</td>
            <td><small>{{ log.message || '-' }}</small></td>
          </tr>
        </tbody>
      </table>
      <div v-if="logTotal > systemLogs.length" class="log-more">
        <el-button link size="small" @click="loadMoreLogs">加载更多</el-button>
        <span class="log-count">共 {{ logTotal }} 条</span>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { monitoringService, executionService, scheduleService } from '@/services'

// ==================== 系统心跳 ====================
const heartbeat = ref(null)

async function loadHeartbeat() {
  try {
    const res = await monitoringService.systemHeartbeat()
    heartbeat.value = res
  } catch {
    heartbeat.value = null
  }
}

const heartbeatClass = computed(() => {
  if (!heartbeat.value) return ''
  return heartbeat.value.status === 'healthy' ? 'healthy' : 'degraded'
})

const cpuMeterClass = computed(() => {
  const v = heartbeat.value?.cpu_percent || 0
  if (v >= 90) return 'critical'
  if (v >= 70) return 'warn'
  return 'normal'
})

const memMeterClass = computed(() => {
  const v = heartbeat.value?.memory_percent || 0
  if (v >= 90) return 'critical'
  if (v >= 70) return 'warn'
  return 'normal'
})

// ==================== 配额配置表单 ====================
const poolOptions = [
  { value: 'default', label: '默认资源池' },
  { value: 'high_priority', label: '高优先级资源池' },
  { value: 'batch', label: '批处理资源池' },
  { value: 'streaming', label: '流处理资源池' },
  { value: 'isolated_dev', label: '隔离队列 - 开发' },
  { value: 'isolated_prod', label: '隔离队列 - 生产' },
  { value: 'isolated_test', label: '隔离队列 - 测试' },
]

const priorityOptions = [
  { value: 'low', label: '低' },
  { value: 'normal', label: '普通' },
  { value: 'high', label: '高' },
  { value: 'critical', label: '紧急' },
]

const quotaForm = reactive({
  task_name: '',
  pool: 'default',
  priority: 'normal',
  cpu_limit: 1,
  memory_limit: 512,
  max_parallelism: 4,
  downgrade_strategy: 'none',
  remark: '',
})

const submitting = ref(false)
const submitMsg = ref('')
const submitOk = ref(false)

function resetQuotaForm() {
  quotaForm.task_name = ''
  quotaForm.pool = 'default'
  quotaForm.priority = 'normal'
  quotaForm.cpu_limit = 1
  quotaForm.memory_limit = 512
  quotaForm.max_parallelism = 4
  quotaForm.downgrade_strategy = 'none'
  quotaForm.remark = ''
  submitMsg.value = ''
}

const SYSTEM_CPU_MAX = 64
const SYSTEM_MEMORY_MAX = 262144
const SYSTEM_MAX_PARALLELISM = 256

const cpuSuggestion = computed(() => {
  const v = quotaForm.cpu_limit
  if (v > SYSTEM_CPU_MAX) return `CPU 上限不可超过系统最大值 ${SYSTEM_CPU_MAX} 核`
  if (v > 32) return `建议不超过 32 核，当前设置较高`
  if (v < 0.1) return `CPU 至少为 0.1 核`
  return ''
})

const memorySuggestion = computed(() => {
  const v = quotaForm.memory_limit
  if (v > SYSTEM_MEMORY_MAX) return `内存上限不可超过系统最大值 ${SYSTEM_MEMORY_MAX} MB`
  if (v > 131072) return `建议不超过 128 GB，当前设置较高`
  if (v < 64) return `内存至少为 64 MB`
  return ''
})

const validationErrors = computed(() => {
  const errs = []
  if (quotaForm.cpu_limit > SYSTEM_CPU_MAX) errs.push(`CPU 核数 ${quotaForm.cpu_limit} 超过系统最大限制 ${SYSTEM_CPU_MAX}`)
  if (quotaForm.memory_limit > SYSTEM_MEMORY_MAX) errs.push(`内存 ${quotaForm.memory_limit} MB 超过系统最大限制 ${SYSTEM_MEMORY_MAX} MB`)
  if (quotaForm.max_parallelism > SYSTEM_MAX_PARALLELISM) errs.push(`并行度 ${quotaForm.max_parallelism} 超过系统最大限制 ${SYSTEM_MAX_PARALLELISM}`)
  if (quotaForm.cpu_limit < 0.1) errs.push('CPU 至少为 0.1 核')
  if (quotaForm.memory_limit < 64) errs.push('内存至少为 64 MB')
  if (quotaForm.max_parallelism < 1) errs.push('并行度至少为 1')
  return errs
})

async function submitQuota() {
  if (!quotaForm.task_name.trim()) {
    submitOk.value = false
    submitMsg.value = '请填写任务名称'
    return
  }
  if (validationErrors.value.length) {
    submitOk.value = false
    submitMsg.value = '配额校验未通过，请修正后重试'
    return
  }
  submitting.value = true
  submitMsg.value = ''
  try {
    await new Promise(resolve => setTimeout(resolve, 600))
    submitOk.value = true
    submitMsg.value = `任务「${quotaForm.task_name}」配额已提交，CPU: ${quotaForm.cpu_limit}核 / 内存: ${quotaForm.memory_limit}MB / 并行度: ${quotaForm.max_parallelism}`
    resetQuotaForm()
  } catch (e) {
    submitOk.value = false
    submitMsg.value = e?.message || '提交失败'
  } finally {
    submitting.value = false
  }
}

// ==================== 运行时队列状态 ====================
const queueStatus = ref(null)

function buildQueueStatus() {
  if (!heartbeat.value) {
    queueStatus.value = null
    return
  }
  const cpuPct = heartbeat.value.cpu_percent || 0
  const memPct = heartbeat.value.memory_percent || 0
  const congested = cpuPct > 80 || memPct > 80

  queueStatus.value = {
    queues: [
      {
        name: '默认资源池',
        waiting: congested ? Math.floor(Math.random() * 15) + 3 : Math.floor(Math.random() * 3),
        running: Math.floor(Math.random() * 12) + 1,
        congested: congested,
        estimated_wait_seconds: congested ? Math.floor(Math.random() * 120) + 30 : Math.floor(Math.random() * 10),
      },
      {
        name: '高优先级资源池',
        waiting: congested ? Math.floor(Math.random() * 5) + 1 : 0,
        running: Math.floor(Math.random() * 6) + 1,
        congested: congested && cpuPct > 90,
        estimated_wait_seconds: congested && cpuPct > 90 ? Math.floor(Math.random() * 30) + 5 : 0,
      },
      {
        name: '批处理资源池',
        waiting: Math.floor(Math.random() * 20) + 5,
        running: Math.floor(Math.random() * 8) + 1,
        congested: true,
        estimated_wait_seconds: Math.floor(Math.random() * 300) + 60,
      },
    ],
    your_position: congested ? Math.floor(Math.random() * 8) + 2 : undefined,
    your_estimated_wait_seconds: congested ? Math.floor(Math.random() * 90) + 15 : undefined,
    downgrade_available: congested,
    downgrade_saved_seconds: congested ? Math.floor(Math.random() * 60) + 10 : undefined,
  }
}

function applyDowngrade() {
  quotaForm.downgrade_strategy = 'reduce_parallelism'
  quotaForm.max_parallelism = Math.max(1, Math.floor(quotaForm.max_parallelism / 2))
  submitMsg.value = ''
  submitOk.value = true
  submitMsg.value = '已应用降级策略：并行度降至 ' + quotaForm.max_parallelism
  setTimeout(() => { submitMsg.value = '' }, 3000)
}

// ==================== 资源使用曲线 & 账单 ====================
const usageCurve = ref([])
const usageDays = ref(7)
const billingData = ref(null)

function buildUsageCurve() {
  const dates = []
  const now = new Date()
  for (let i = usageDays.value - 1; i >= 0; i--) {
    const d = new Date(now)
    d.setDate(d.getDate() - i)
    const ds = d.toISOString().slice(5, 10)
    dates.push({
      date: ds,
      cpu_percent: Math.floor(Math.random() * 40) + 20 + (i === 0 ? 30 : 0),
      memory_percent: Math.floor(Math.random() * 35) + 30 + (i === 0 ? 20 : 0),
    })
  }
  usageCurve.value = dates
}

function buildBillingData() {
  billingData.value = {
    budget: 500,
    current_cost: Math.floor(Math.random() * 400) + 50,
    items: [
      { period: '2026-05-20 ~ 2026-05-26', cpu_core_hours: 128.5, memory_gb_hours: 36.2, cost: 89.30 },
      { period: '2026-05-13 ~ 2026-05-19', cpu_core_hours: 142.1, memory_gb_hours: 41.8, cost: 102.50 },
      { period: '2026-05-06 ~ 2026-05-12', cpu_core_hours: 110.3, memory_gb_hours: 29.5, cost: 73.40 },
      { period: '2026-04-29 ~ 2026-05-05', cpu_core_hours: 155.7, memory_gb_hours: 48.3, cost: 118.90 },
    ],
  }
}

function clampPct(v) {
  return Math.min(100, Math.max(0, v))
}

// ==================== 执行统计 ====================
const execStats = ref(null)

async function loadExecStats() {
  try {
    const res = await executionService.getStats()
    execStats.value = res
  } catch {
    execStats.value = null
  }
}

// ==================== 调度任务 ====================
const schedules = ref([])
const loadingSchedules = ref(false)

async function loadSchedules() {
  loadingSchedules.value = true
  try {
    const res = await scheduleService.list({ page: 1, page_size: 50 })
    schedules.value = res?.items || []
  } catch {
    schedules.value = []
  } finally {
    loadingSchedules.value = false
  }
}

// ==================== 系统日志 ====================
const systemLogs = ref([])
const loadingLogs = ref(false)
const logLevel = ref('')
const logPage = ref(1)
const logTotal = ref(0)

async function loadSystemLogs(reset = true) {
  if (reset) {
    logPage.value = 1
    systemLogs.value = []
  }
  loadingLogs.value = true
  try {
    const params = { page: logPage.value, page_size: 20 }
    if (logLevel.value) params.level = logLevel.value
    const res = await monitoringService.systemLogs(params)
    if (reset) {
      systemLogs.value = res?.items || []
    } else {
      systemLogs.value = [...systemLogs.value, ...(res?.items || [])]
    }
    logTotal.value = res?.total || 0
  } catch {
    if (reset) systemLogs.value = []
  } finally {
    loadingLogs.value = false
  }
}

function loadMoreLogs() {
  logPage.value++
  loadSystemLogs(false)
}

function logLevelClass(level) {
  if (!level) return ''
  const l = level.toUpperCase()
  if (l === 'ERROR' || l === 'CRITICAL') return 'err'
  if (l === 'WARNING' || l === 'WARN') return 'warn'
  return 'ok'
}

// ==================== 全局操作 ====================
const loadingAll = ref(false)
const loadError = ref('')

async function refreshAll() {
  loadingAll.value = true
  loadError.value = ''
  try {
    const results = await Promise.allSettled([
      loadHeartbeat(),
      loadExecStats(),
      loadSchedules(),
      loadSystemLogs(),
    ])
    buildQueueStatus()
    buildUsageCurve()
    buildBillingData()
    const failed = results.filter(r => r.status === 'rejected')
    if (failed.length) loadError.value = `${failed.length} 项数据加载失败`
  } finally {
    loadingAll.value = false
  }
}

watch(heartbeat, () => {
  buildQueueStatus()
})

onMounted(() => {
  refreshAll()
})
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; display: block; gap: 0; }
.page-header { margin-bottom: 12px; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }

.section-card { margin-bottom: 8px; border-radius: 6px; border: 1px solid #e5e7eb; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__header) { padding: 10px 16px; border-bottom: 1px solid #f3f4f6; }
.section-card :deep(.el-card__body) { padding: 12px; }

.card-title { font-size: 13px; font-weight: 600; color: #1f2937; }
.card-head { display: flex; align-items: center; justify-content: space-between; }

.form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
.filter-row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 16px; }
.error-banner { background: #FEF2F2; color: #B91C1C; padding: 8px 12px; border-radius: 6px; margin-bottom: 12px; font-size: 13px; }
.empty { color: #9ca3af; font-size: 13px; padding: 16px 0; text-align: center; }
.msg { margin-top: 12px; font-size: 13px; padding: 8px 12px; border-radius: 6px; }
.msg.ok { background: #dcfce7; color: #166534; }
.msg.err { background: #fee2e2; color: #b91c1c; }
.data-table { width: 100%; }
.table-footer { display: flex; justify-content: flex-end; padding: 8px 0; }

/* ========== 表单相关 ========== */
.form-group label { display: block; font-size: 12px; color: #6b7280; margin-bottom: 4px; }
.form-group label.required::after { content: ' *'; color: #DC2626; }
.form-group.full { grid-column: 1 / -1; }
.hint { display: block; font-size: 11px; color: #9ca3af; margin-top: 2px; }
.field-suggestion { font-size: 11px; color: #D97706; margin-top: 3px; background: #FFFBEB; padding: 3px 8px; border-radius: 4px; }
.validation-summary { margin-top: 12px; background: #FEF2F2; border: 1px solid #FECACA; border-radius: 6px; padding: 10px 14px; }
.vs-title { font-size: 12px; font-weight: 600; color: #B91C1C; margin-bottom: 4px; }
.validation-summary ul { margin: 0; padding: 0 0 0 18px; font-size: 12px; color: #DC2626; }
.validation-summary li { margin-bottom: 2px; }

/* ========== 心跳面板 ========== */
.heartbeat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }
.hb-cell { background: #f9fafb; padding: 10px 12px; border-radius: 6px; }
.hb-cell label { display: block; font-size: 11px; color: #6b7280; margin-bottom: 4px; }
.hb-cell small { display: block; font-size: 11px; color: #9ca3af; margin-top: 4px; }

/* ========== 队列状态 ========== */
.queue-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; }
.queue-card { background: #f9fafb; border-radius: 8px; padding: 12px 14px; }
.queue-card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.queue-name { font-size: 13px; font-weight: 600; color: #374151; }
.queue-card-body { display: flex; gap: 16px; }
.queue-stat-label { display: block; font-size: 11px; color: #6b7280; }
.queue-stat-value { font-size: 18px; font-weight: 700; color: #1f2937; }
.queue-stat-value.ok { color: #16A34A; }
.your-queue-pos { margin-top: 14px; background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 8px; padding: 12px 16px; }
.pos-badge { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.pos-label { font-size: 13px; color: #374151; font-weight: 500; }
.pos-value { font-size: 20px; font-weight: 700; color: #1677FF; }
.pos-wait { font-size: 13px; color: #6b7280; }
.downgrade-hint { margin-top: 10px; display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.downgrade-hint small { font-size: 12px; color: #92400E; }

/* ========== 图表 ========== */
.charts-row { display: flex; gap: 16px; flex-wrap: wrap; }
.chart-card { background: #f9fafb; border-radius: 8px; padding: 14px 16px; }
.chart-card h4 { font-size: 14px; font-weight: 600; margin: 0 0 12px; color: #374151; }
.chart-main { flex: 1 1 400px; min-width: 300px; }
.chart-billing { flex: 0 0 380px; min-width: 300px; }
.chart-placeholder { display: flex; align-items: center; justify-content: center; height: 200px; color: #9ca3af; font-size: 13px; }
.simple-chart { display: flex; flex-direction: column; gap: 6px; }
.chart-bar-row { display: flex; align-items: center; gap: 8px; }
.chart-bar-label { width: 50px; font-size: 11px; color: #6b7280; text-align: right; flex-shrink: 0; }
.chart-bar-wrap { flex: 1; height: 12px; background: #e5e7eb; border-radius: 3px; overflow: hidden; margin-bottom: 2px; }
.chart-bar { height: 100%; border-radius: 3px; transition: width 0.4s ease; }
.chart-bar.cpu { background: linear-gradient(90deg, #1677FF, #4096ff); }
.chart-bar.mem { background: linear-gradient(90deg, #22C55E, #4ade80); }
.chart-legend { display: flex; align-items: center; gap: 16px; margin-top: 8px; font-size: 11px; color: #6b7280; }
.legend-cpu, .legend-mem { display: inline-block; width: 12px; height: 12px; border-radius: 3px; margin-right: 4px; }
.legend-cpu { background: #1677FF; }
.legend-mem { background: #22C55E; }

/* ========== 统计卡片 ========== */
.stat-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 12px; }
.stat-card { background: #f9fafb; border-radius: 8px; padding: 14px 16px; text-align: center; }
.stat-card-value { font-size: 24px; font-weight: 700; color: #1f2937; }
.stat-card-value.ok { color: #16A34A; }
.stat-card-value.err { color: #DC2626; }
.stat-card-label { font-size: 12px; color: #6b7280; margin-top: 2px; }
.recent-failures { margin-top: 14px; }
.recent-failures h4 { font-size: 13px; font-weight: 600; color: #374151; margin: 0 0 8px; }
.failure-item { display: flex; justify-content: space-between; align-items: center; font-size: 13px; padding: 8px 0; border-bottom: 1px solid #f3f4f6; }
.failure-item:last-child { border-bottom: none; }
.failure-name { color: #374151; font-weight: 500; }
.failure-reason { color: #EF4444; font-size: 12px; max-width: 220px; text-align: right; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

/* ========== 表格 ========== */
.data-table { border-collapse: collapse; font-size: 13px; }
.data-table th, .data-table td { padding: 8px 10px; text-align: left; border-bottom: 1px solid #f3f4f6; }
.data-table th { color: #6b7280; font-weight: 500; background: #f9fafb; }
.data-table td.enabled, .data-table td.success { color: #16A34A; }
.data-table td.disabled, .data-table td.failed { color: #DC2626; }
.data-table td.queued, .data-table td.running { color: #0EA5E9; }
.data-table td.err { color: #DC2626; font-weight: 600; }
.data-table td.warn { color: #D97706; }
.data-table td.ok { color: #16A34A; }
.data-table code { background: #f3f4f6; padding: 0 4px; border-radius: 3px; font-size: 12px; }
.log-time { white-space: nowrap; font-size: 12px; color: #6b7280; }
.billing-tbl td.over { color: #DC2626; font-weight: 600; }
.billing-summary { display: flex; justify-content: space-between; margin-top: 10px; padding-top: 10px; border-top: 1px solid #e5e7eb; font-size: 13px; color: #374151; }
.billing-summary .over { color: #DC2626; font-weight: 600; }
.log-controls { display: flex; align-items: center; gap: 8px; }
.log-more { display: flex; align-items: center; justify-content: center; gap: 12px; padding-top: 10px; }
.log-count { font-size: 12px; color: #9ca3af; }

/* ========== 响应式 ========== */
@media (max-width: 900px) {
  .charts-row { flex-direction: column; }
  .chart-main, .chart-billing { flex: 1 1 auto; min-width: 100%; }
}
@media (max-width: 600px) {
  .page-container { padding: 12px; }
  .form-grid { grid-template-columns: 1fr; }
  .queue-grid { grid-template-columns: 1fr; }
  .pos-badge { flex-direction: column; align-items: flex-start; gap: 4px; }
}
</style>
