<template>
  <div class="page-container">
    <div class="page-header">
      <div class="page-header-text">
        <h1>实时运行监控面板</h1>
        <p>聚合系统健康、API 流量、调度执行与通知发送的实时状态。</p>
      </div>
      <el-button @click="refreshAll" :loading="loading">刷新</el-button>
    </div>

    <div v-if="loadError" class="error-banner">{{ loadError }}</div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">健康状态</span>
      </template>
      <div v-if="!health && loading" class="empty">加载中…</div>
      <div v-else-if="!health" class="empty">暂无数据</div>
      <div v-else class="health-grid">
        <div class="cell">
          <label>整体</label>
          <span :class="['status-tag', health.status]">{{ health.status }}</span>
        </div>
        <div class="cell">
          <label>数据库</label>
          <span :class="['status-tag', health.database?.status]">{{ health.database?.status }}</span>
          <small>{{ health.database?.latency_ms }} ms</small>
        </div>
        <div class="cell">
          <label>缓存</label>
          <span :class="['status-tag', health.cache?.status]">{{ health.cache?.status }}</span>
          <small>{{ health.cache?.latency_ms }} ms</small>
        </div>
        <div class="cell time">
          <label>时间</label>
          <small>{{ health.time }}</small>
        </div>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">系统指标</span>
      </template>
      <div v-if="!systemMetrics && loading" class="empty">加载中…</div>
      <div v-else-if="!systemMetrics" class="empty">暂无数据</div>
      <div v-else-if="systemMetrics.unavailable" class="empty">
        系统指标不可用：{{ systemMetrics.reason }}
      </div>
      <div v-else class="metrics-grid">
        <div class="metric">
          <label>CPU</label>
          <div>{{ systemMetrics.cpu_percent }}%</div>
        </div>
        <div class="metric">
          <label>内存</label>
          <div>{{ systemMetrics.memory_percent }}%</div>
          <small>{{ systemMetrics.memory_total_mb }} MB</small>
        </div>
        <div class="metric">
          <label>磁盘</label>
          <div>{{ systemMetrics.disk_percent }}%</div>
          <small>{{ systemMetrics.disk_free_gb }} GB 可用</small>
        </div>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">API 流量（最近 {{ apiMetrics?.window_hours || 24 }}h）</span>
      </template>
      <div v-if="!apiMetrics && loading" class="empty">加载中…</div>
      <div v-else-if="!apiMetrics" class="empty">暂无数据</div>
      <div v-else>
        <div class="kv">
          <div class="kv-item">
            <label>总请求</label>
            <b>{{ apiMetrics.total_requests }}</b>
          </div>
          <div class="kv-item">
            <label>成功</label>
            <b class="ok">{{ apiMetrics.success }}</b>
          </div>
          <div class="kv-item">
            <label>失败</label>
            <b class="err">{{ apiMetrics.failed }}</b>
          </div>
        </div>
        <table v-if="apiMetrics.by_module?.length" class="data-table">
          <thead>
            <tr><th>模块</th><th>请求数</th></tr>
          </thead>
          <tbody>
            <tr v-for="m in apiMetrics.by_module" :key="m.module">
              <td>{{ m.module || '(unknown)' }}</td>
              <td>{{ m.count }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">调度执行</span>
      </template>
      <div v-if="!scheduleStatus && loading" class="empty">加载中…</div>
      <div v-else-if="!scheduleStatus" class="empty">暂无数据</div>
      <div v-else>
        <div class="kv">
          <div class="kv-item">
            <label>总执行次数</label>
            <b>{{ scheduleStatus.total_executions }}</b>
          </div>
          <div class="kv-item">
            <label>成功</label>
            <b class="ok">{{ scheduleStatus.success }}</b>
          </div>
          <div class="kv-item">
            <label>失败</label>
            <b class="err">{{ scheduleStatus.failed }}</b>
          </div>
          <div class="kv-item">
            <label>运行中</label>
            <b>{{ scheduleStatus.running }}</b>
          </div>
        </div>
        <table v-if="scheduleStatus.recent?.length" class="data-table">
          <thead>
            <tr><th>ID</th><th>调度</th><th>触发</th><th>状态</th><th>开始时间</th></tr>
          </thead>
          <tbody>
            <tr v-for="r in scheduleStatus.recent" :key="r.id">
              <td>{{ r.id }}</td>
              <td>#{{ r.schedule_id }}</td>
              <td>{{ r.trigger }}</td>
              <td><span :class="['status-tag', r.status]">{{ r.status }}</span></td>
              <td>{{ r.started_at }}</td>
            </tr>
          </tbody>
        </table>
        <div v-else class="empty">暂无最近执行记录</div>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">通知发送</span>
      </template>
      <div v-if="!notificationStatus && loading" class="empty">加载中…</div>
      <div v-else-if="!notificationStatus" class="empty">暂无数据</div>
      <div v-else>
        <div class="kv">
          <div class="kv-item">
            <label>总记录</label>
            <b>{{ notificationStatus.total }}</b>
          </div>
          <div class="kv-item">
            <label>已发送</label>
            <b class="ok">{{ notificationStatus.sent }}</b>
          </div>
          <div class="kv-item">
            <label>失败</label>
            <b class="err">{{ notificationStatus.failed }}</b>
          </div>
          <div class="kv-item">
            <label>排队</label>
            <b>{{ notificationStatus.pending }}</b>
          </div>
        </div>
        <table v-if="notificationStatus.recent?.length" class="data-table">
          <thead>
            <tr><th>ID</th><th>渠道</th><th>类型</th><th>状态</th><th>时间</th></tr>
          </thead>
          <tbody>
            <tr v-for="r in notificationStatus.recent" :key="r.id">
              <td>{{ r.id }}</td>
              <td>#{{ r.channel_id || '-' }}</td>
              <td>{{ r.channel_type }}</td>
              <td><span :class="['status-tag', r.status]">{{ r.status }}</span></td>
              <td>{{ r.sent_at || r.created_at }}</td>
            </tr>
          </tbody>
        </table>
        <div v-else class="empty">暂无最近通知记录</div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { monitoringService } from '@/services'

const loading = ref(false)
const loadError = ref('')
const health = ref(null)
const systemMetrics = ref(null)
const apiMetrics = ref(null)
const scheduleStatus = ref(null)
const notificationStatus = ref(null)

async function refreshAll() {
  loading.value = true; loadError.value = ''
  try {
    const [h, sm, am, ss, ns] = await Promise.allSettled([
      monitoringService.health(),
      monitoringService.systemMetrics(),
      monitoringService.apiMetrics({ hours: 24 }),
      monitoringService.scheduleStatus(),
      monitoringService.notificationStatus(),
    ])
    health.value             = h.status === 'fulfilled' ? h.value : null
    systemMetrics.value      = sm.status === 'fulfilled' ? sm.value : null
    apiMetrics.value         = am.status === 'fulfilled' ? am.value : null
    scheduleStatus.value     = ss.status === 'fulfilled' ? ss.value : null
    notificationStatus.value = ns.status === 'fulfilled' ? ns.value : null
    const failed = [h, sm, am, ss, ns].filter(r => r.status === 'rejected')
    if (failed.length) loadError.value = `${failed.length} 项数据加载失败`
  } finally {
    loading.value = false
  }
}

onMounted(refreshAll)
</script>

<style scoped>
.page-container {
  padding: 16px;
  min-height: calc(100vh - 56px);
  background: #f5f7fa;
  display: block;
  gap: 0;
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 12px;
}

.page-header-text {
  flex: 1;
}

.page-header h1 {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 4px;
  color: #1f2937;
}

.page-header p {
  font-size: 12px;
  color: #6b7280;
  margin: 0;
}

.error-banner {
  background: #fef2f2;
  color: #b91c1c;
  padding: 10px 16px;
  border: 1px solid #fecaca;
  border-radius: 8px;
  margin-bottom: 16px;
  font-size: 13px;
}

.section-card {
  margin-bottom: 8px;
  border-radius: 6px;
  box-shadow: 0 1px 2px rgba(0,0,0,.03);
  border: 1px solid #e5e7eb;
  background: #ffffff;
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

.empty {
  color: #9ca3af;
  font-size: 13px;
  padding: 16px 0;
  text-align: center;
}

.health-grid,
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 12px;
}

.cell,
.metric {
  background: #f9fafb;
  padding: 12px 14px;
  border-radius: 8px;
  border: 1px solid #f3f4f6;
}

.cell label,
.metric label {
  display: block;
  font-size: 11px;
  color: #6b7280;
  margin-bottom: 4px;
}

.metric div {
  font-size: 22px;
  font-weight: 600;
  color: #1f2937;
}

.cell small,
.metric small {
  display: block;
  font-size: 11px;
  color: #9ca3af;
  margin-top: 2px;
}

.status-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
  line-height: 1.6;
}

.status-tag.healthy,
.status-tag.ok,
.status-tag.success,
.status-tag.sent {
  background: #dcfce7;
  color: #166534;
}

.status-tag.degraded,
.status-tag.error,
.status-tag.mismatch,
.status-tag.failed {
  background: #fef3c7;
  color: #92400e;
}

.status-tag.running,
.status-tag.pending {
  background: #dbeafe;
  color: #1e40af;
}

.status-tag.unknown {
  background: #f3f4f6;
  color: #6b7280;
}

.kv {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.kv-item label {
  display: block;
  font-size: 11px;
  color: #6b7280;
}

.kv-item b {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
}

.kv-item b.ok {
  color: #16a34a;
}

.kv-item b.err {
  color: #dc2626;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.data-table th,
.data-table td {
  padding: 10px 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
}

.data-table th {
  color: #374151;
  font-weight: 600;
  font-size: 13px;
  background: #f9fafb;
}

.data-table td {
  color: #374151;
}

.data-table tbody tr:hover {
  background: #fafafa;
}
</style>
