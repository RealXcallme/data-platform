<template>
  <div class="page-container">
    <div class="page-header">
      <div class="page-header-text">
        <h1>可视化分析</h1>
        <p>聚合看板、ETL 运行与最近活动趋势的真实数据。</p>
      </div>
      <el-button @click="loadAll" :loading="loading">刷新</el-button>
    </div>

    <div v-if="loadError" class="error-banner">{{ loadError }}</div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">资源概览</span>
      </template>
      <div v-if="!overview && loading" class="empty">加载中…</div>
      <div v-else-if="!overview" class="empty">暂无数据</div>
      <div v-else class="overview-grid">
        <div class="ov-card"><label>数据源</label><b>{{ overview.datasource_count }}</b></div>
        <div class="ov-card"><label>ETL 流程</label><b>{{ overview.etl_flow_count }}</b></div>
        <div class="ov-card"><label>看板</label><b>{{ overview.dashboard_count }}</b></div>
        <div class="ov-card"><label>同步任务</label><b>{{ overview.sync_task_count }}</b></div>
        <div class="ov-card"><label>ETL 总运行</label><b>{{ overview.etl_run_total }}</b></div>
        <div class="ov-card success"><label>成功</label><b>{{ overview.etl_run_success }}</b></div>
        <div class="ov-card error"><label>失败</label><b>{{ overview.etl_run_failed }}</b></div>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">最近 7 日趋势</span>
      </template>
      <div v-if="!trends && loading" class="empty">加载中…</div>
      <div v-else-if="!trends" class="empty">暂无数据</div>
      <div v-else>
        <v-chart v-if="hasChart" :option="chartOption" autoresize style="height:240px" />
        <table v-else class="data-table">
          <thead>
            <tr><th>日期</th><th>新数据源</th><th>新 ETL</th><th>新看板</th><th>ETL 运行</th></tr>
          </thead>
          <tbody>
            <tr v-for="(d, i) in trends.datasource" :key="d.date">
              <td>{{ d.date }}</td>
              <td>{{ d.count }}</td>
              <td>{{ trends.etl_flow[i]?.count ?? 0 }}</td>
              <td>{{ trends.dashboard[i]?.count ?? 0 }}</td>
              <td>{{ trends.etl_run[i]?.count ?? 0 }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">看板列表 ({{ dashboards.length }})</span>
      </template>
      <div v-if="!dashboards.length && !loading" class="empty">暂无看板，请到「分析看板」页面创建。</div>
      <table v-else class="data-table">
        <thead>
          <tr><th>ID</th><th>名称</th><th>状态</th><th>组件数</th><th>更新时间</th><th>操作</th></tr>
        </thead>
        <tbody>
          <tr v-for="d in dashboards" :key="d.id">
            <td>#{{ d.id }}</td>
            <td>{{ d.name }}</td>
            <td><span :class="['status-tag', d.status]">{{ d.status }}</span></td>
            <td>{{ d.widget_count ?? 0 }}</td>
            <td>{{ d.updated_at }}</td>
            <td><el-button link type="primary" size="small" @click="$router.push(`/dashboards/${d.id}`)">打开</el-button></td>
          </tr>
        </tbody>
      </table>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">最近活动</span>
      </template>
      <div v-if="!recent.length && !loading" class="empty">暂无最近活动</div>
      <table v-else class="data-table">
        <thead>
          <tr><th>类型</th><th>ID</th><th>关联</th><th>状态</th><th>时间</th></tr>
        </thead>
        <tbody>
          <tr v-for="r in recent" :key="r.type + '-' + r.id">
            <td>{{ r.type }}</td>
            <td>#{{ r.id }}</td>
            <td>{{ r.flow_id ? `flow #${r.flow_id}` : (r.name || '-') }}</td>
            <td><span :class="['status-tag', r.status]">{{ r.status }}</span></td>
            <td>{{ r.created_at || r.last_run_at || r.updated_at }}</td>
          </tr>
        </tbody>
      </table>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">看板数据汇总</span>
          <div class="range-tabs">
            <button
              v-for="opt in rangeOptions"
              :key="opt.value"
              :class="['range-tab', { active: dashboardRange === opt.value }]"
              @click="switchDashboardRange(opt.value)"
            >{{ opt.label }}</button>
          </div>
        </div>
      </template>
      <div v-if="dashboardLoading" class="empty">加载中…</div>
      <div v-else-if="dashboardError" class="empty error-text">{{ dashboardError }}</div>
      <div v-else-if="!dashboardSummary" class="empty">暂无数据</div>
      <div v-else class="overview-grid">
        <div class="ov-card"><label>总访问量</label><b>{{ dashboardSummary.total_views ?? 0 }}</b></div>
        <div class="ov-card"><label>活跃用户</label><b>{{ dashboardSummary.active_users ?? 0 }}</b></div>
        <div class="ov-card"><label>导出次数</label><b>{{ dashboardSummary.exports ?? 0 }}</b></div>
        <div class="ov-card"><label>分享次数</label><b>{{ dashboardSummary.shares ?? 0 }}</b></div>
        <div class="ov-card"><label>组件查询</label><b>{{ dashboardSummary.widget_queries ?? 0 }}</b></div>
        <div class="ov-card"><label>版本快照</label><b>{{ dashboardSummary.versions ?? 0 }}</b></div>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">分析审计日志</span>
      </template>
      <div class="audit-filters">
        <el-select v-model="auditFilters.module" placeholder="全部模块" size="small" class="filter-select" @change="loadAuditLogs">
          <el-option label="全部模块" value="" />
          <el-option label="看板" value="dashboard" />
          <el-option label="数据源" value="datasource" />
          <el-option label="ETL" value="etl" />
          <el-option label="同步任务" value="sync" />
        </el-select>
        <el-select v-model="auditFilters.action" placeholder="全部操作" size="small" class="filter-select" @change="loadAuditLogs">
          <el-option label="全部操作" value="" />
          <el-option label="创建" value="post" />
          <el-option label="编辑" value="put" />
          <el-option label="删除" value="delete" />
          <el-option label="运行" value="run" />
        </el-select>
        <el-select v-model="auditFilters.status" placeholder="全部状态" size="small" class="filter-select" @change="loadAuditLogs">
          <el-option label="全部状态" value="" />
          <el-option label="成功" value="success" />
          <el-option label="失败" value="failed" />
        </el-select>
        <el-button size="small" :loading="auditLoading" @click="loadAuditLogs">
          {{ auditLoading ? '查询中…' : '查询' }}
        </el-button>
      </div>
      <div v-if="auditError" class="empty error-text">{{ auditError }}</div>
      <div v-else-if="!auditLogs.length && !auditLoading" class="empty">暂无审计日志</div>
      <table v-else class="data-table">
        <thead>
          <tr>
            <th>时间</th>
            <th>模块</th>
            <th>操作</th>
            <th>资源名称</th>
            <th>操作者</th>
            <th>IP</th>
            <th>状态</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="log in auditLogs" :key="log.id">
            <td>{{ log.created_at }}</td>
            <td>{{ log.module }}</td>
            <td>{{ log.action }}</td>
            <td>{{ log.resource_name || '-' }}</td>
            <td>{{ log.operator || '-' }}</td>
            <td><code>{{ log.ip || '-' }}</code></td>
            <td><span :class="['status-tag', log.status]">{{ log.status }}</span></td>
          </tr>
        </tbody>
      </table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import VChart from 'vue-echarts'
import { analysisService, analyticsService } from '@/services'

const overview = ref(null)
const trends = ref(null)
const dashboards = ref([])
const recent = ref([])
const loading = ref(false)
const loadError = ref('')

const hasChart = computed(() => !!trends.value && (trends.value.datasource?.length || 0) > 0)

const chartOption = computed(() => {
  if (!trends.value) return {}
  const dates = trends.value.datasource.map(d => d.date)
  const series = (label, key) => ({
    name: label, type: 'line', smooth: true,
    data: trends.value[key].map(d => d.count),
  })
  return {
    tooltip: { trigger: 'axis' },
    legend: { data: ['新数据源', '新 ETL', '新看板', 'ETL 运行'] },
    grid: { left: 40, right: 16, top: 30, bottom: 30 },
    xAxis: { type: 'category', data: dates, boundaryGap: false },
    yAxis: { type: 'value', minInterval: 1 },
    series: [
      series('新数据源', 'datasource'),
      series('新 ETL', 'etl_flow'),
      series('新看板', 'dashboard'),
      series('ETL 运行', 'etl_run'),
    ],
  }
})

async function loadAll() {
  loading.value = true; loadError.value = ''
  try {
    const [ov, tr, db, ra] = await Promise.allSettled([
      analysisService.overview(),
      analysisService.trends({ days: 7 }),
      analyticsService.listDashboards({ page: 1, page_size: 50 }),
      analysisService.recentActivity({ limit: 10 }),
    ])
    overview.value   = ov.status === 'fulfilled' ? ov.value : null
    trends.value     = tr.status === 'fulfilled' ? tr.value : null
    dashboards.value = db.status === 'fulfilled' ? (db.value?.items || []) : []
    recent.value     = ra.status === 'fulfilled'
      ? [...(ra.value?.etl_runs || []), ...(ra.value?.sync_tasks || [])]
      : []
    const failed = [ov, tr, db, ra].filter(r => r.status === 'rejected')
    if (failed.length) loadError.value = `${failed.length} 项数据加载失败`
  } finally { loading.value = false }
}

const rangeOptions = [
  { label: '今日', value: 'today' },
  { label: '本周', value: 'week' },
  { label: '本月', value: 'month' },
]

const dashboardRange = ref('today')
const dashboardSummary = ref(null)
const dashboardLoading = ref(false)
const dashboardError = ref('')

async function loadDashboardData() {
  dashboardLoading.value = true
  dashboardError.value = ''
  try {
    const res = await analysisService.dashboardData({ range: dashboardRange.value })
    dashboardSummary.value = res
  } catch (e) {
    dashboardError.value = e?.message || '加载看板数据失败'
    dashboardSummary.value = null
  } finally {
    dashboardLoading.value = false
  }
}

function switchDashboardRange(range) {
  dashboardRange.value = range
  loadDashboardData()
}

const auditFilters = reactive({
  module: '',
  action: '',
  status: '',
})

const auditLogs = ref([])
const auditLoading = ref(false)
const auditError = ref('')

async function loadAuditLogs() {
  auditLoading.value = true
  auditError.value = ''
  try {
    const params = { limit: 20 }
    if (auditFilters.module) params.module = auditFilters.module
    if (auditFilters.action) params.action = auditFilters.action
    if (auditFilters.status) params.status = auditFilters.status
    const res = await analysisService.auditLogs(params)
    auditLogs.value = res?.items || res || []
  } catch (e) {
    auditError.value = e?.message || '加载审计日志失败'
    auditLogs.value = []
  } finally {
    auditLoading.value = false
  }
}

onMounted(() => {
  loadAll()
  loadDashboardData()
  loadAuditLogs()
})
</script>

<style scoped>
.page-container {
  padding: 24px;
  min-height: calc(100vh - 56px);
  background: #f5f7fa;
  display: block;
  gap: 0;
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 20px;
}

.page-header-text {
  flex: 1;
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
  padding: 12px;
}

.card-title {
  font-size: 13px;
  font-weight: 600;
  color: #1f2937;
}

.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.empty {
  color: #9ca3af;
  font-size: 13px;
  padding: 16px 0;
  text-align: center;
}

.error-text {
  color: #dc2626;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 12px;
}

.ov-card {
  background: #f9fafb;
  border: 1px solid #f3f4f6;
  padding: 12px 14px;
  border-radius: 6px;
}

.ov-card label {
  display: block;
  font-size: 11px;
  color: #6b7280;
  margin-bottom: 4px;
}

.ov-card b {
  font-size: 22px;
  font-weight: 600;
  color: #1f2937;
}

.ov-card.success b {
  color: #16a34a;
}

.ov-card.error b {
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

.status-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
  line-height: 1.6;
}

.status-tag.active,
.status-tag.success {
  background: #dcfce7;
  color: #166534;
}

.status-tag.failed {
  background: #fee2e2;
  color: #b91c1c;
}

.status-tag.running,
.status-tag.pending {
  background: #dbeafe;
  color: #1e40af;
}

.status-tag.draft,
.status-tag.archived {
  background: #f3f4f6;
  color: #6b7280;
}

.range-tabs {
  display: flex;
  gap: 4px;
}

.range-tab {
  padding: 4px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  background: #fff;
  color: #6b7280;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.15s;
}

.range-tab:hover {
  border-color: #93c5fd;
  color: #2563eb;
}

.range-tab.active {
  background: #1677ff;
  color: #fff;
  border-color: #1677ff;
}

.audit-filters {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.filter-select {
  width: 130px;
}

code {
  font-size: 11px;
  color: #6b7280;
  background: #f3f4f6;
  padding: 2px 6px;
  border-radius: 4px;
}
</style>
