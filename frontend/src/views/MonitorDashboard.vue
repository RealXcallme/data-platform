<template>
  <div class="page-container">
    <div class="page-header">
      <h1>监控面板</h1>
      <p>查看任务执行状态，监控系统运行情况</p>
    </div>

    <!-- ==================== 统计卡片 ==================== -->
    <div class="stat-cards">
      <el-card v-for="card in statCards" :key="card.label" shadow="never" class="stat-item">
        <div class="stat-inner">
          <div class="stat-icon" :style="{ background: card.bg, color: card.color }">
            <el-icon :size="22"><component :is="card.icon" /></el-icon>
          </div>
          <div class="stat-body">
            <div class="stat-number">{{ card.value }}</div>
            <div class="stat-label">{{ card.label }}</div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- ==================== 图表 + 最近失败 ==================== -->
    <div class="charts-row">
      <div class="chart-card chart-main">
        <h4 class="chart-title">最近 7 日执行趋势</h4>
        <v-chart
          v-if="trendData.length"
          :option="trendOption"
          autoresize
          style="height: 220px"
        />
        <el-empty v-else description="暂无趋势数据" :image-size="80" />
      </div>
      <div class="chart-side">
        <div class="chart-card chart-pie">
          <h4 class="chart-title">成功/失败占比</h4>
          <v-chart
            v-if="todayTotal > 0"
            :option="pieOption"
            autoresize
            style="height: 130px"
          />
          <el-empty v-else description="今日无数据" :image-size="60" />
        </div>
        <div class="chart-card chart-failures">
          <h4 class="chart-title">最近失败</h4>
          <div v-if="recentFailures.length" class="failure-list">
            <div v-for="f in recentFailures" :key="f.id" class="failure-item">
              <span class="failure-name">{{ f.taskName }}</span>
              <span class="failure-reason">{{ f.errorMessage || '未知错误' }}</span>
            </div>
          </div>
          <el-empty v-else description="无失败记录" :image-size="60" />
        </div>
      </div>
    </div>

    <!-- ==================== 搜索栏 ==================== -->
    <el-card shadow="never" class="section-card">
      <template #header><span class="card-title">筛选</span></template>
      <div class="search-bar">
        <el-input
          v-model="filters.search"
          placeholder="搜索任务名称或数据源"
          clearable
          class="search-input"
          @clear="handleSearch"
          @keyup.enter="handleSearch"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>

        <el-select
          v-model="filters.status"
          placeholder="全部状态"
          clearable
          class="filter-select"
          @change="handleSearch"
        >
          <el-option label="运行中" value="running" />
          <el-option label="成功" value="success" />
          <el-option label="失败" value="failed" />
          <el-option label="待执行" value="pending" />
        </el-select>

        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="-"
          start-placeholder="开始"
          end-placeholder="结束"
          value-format="YYYY-MM-DD"
          class="filter-date"
          @change="handleSearch"
        />

        <el-button :icon="RefreshRight" @click="handleReset">重置</el-button>
      </div>
    </el-card>

    <!-- ==================== 错误态 ==================== -->
    <el-card v-if="hasError" shadow="never" class="error-card">
      <el-result icon="error" title="加载失败" sub-title="无法获取执行记录，请检查网络连接">
        <template #extra>
          <el-button type="primary" @click="handleRefresh">重试</el-button>
        </template>
      </el-result>
    </el-card>

    <!-- ==================== 表格 ==================== -->
    <el-card v-else shadow="never" class="section-card">
      <template #header><span class="card-title">执行记录 ({{ filteredTotal }})</span></template>
      <el-table
        v-loading="loading"
        :data="paginatedRecords"
        stripe
        size="small"
        style="width: 100%; cursor: pointer"
        @row-click="openDetail"
        empty-text="暂无执行记录"
      >
        <el-table-column prop="taskName" label="任务名称" min-width="160" show-overflow-tooltip />

        <el-table-column label="数据源" width="130">
          <template #default="{ row }">{{ row.datasourceName || '-' }}</template>
        </el-table-column>

        <el-table-column label="状态" width="85">
          <template #default="{ row }">
            <el-tag :type="row.statusTag" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column label="触发" width="65">
          <template #default="{ row }">
            <span class="trigger-text">{{ row.triggerType === 'scheduled' ? '定时' : '手动' }}</span>
          </template>
        </el-table-column>

        <el-table-column label="耗时" width="75">
          <template #default="{ row }">{{ row.duration ? row.duration + 's' : '-' }}</template>
        </el-table-column>

        <el-table-column label="行数" width="90">
          <template #default="{ row }">{{ formatNumber(row.rowsSynced) }}</template>
        </el-table-column>

        <el-table-column label="执行时间" width="155">
          <template #default="{ row }">{{ row.startedAt }}</template>
        </el-table-column>
      </el-table>

      <div class="table-footer" v-if="filteredTotal > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="filteredTotal"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          background
          small
        />
      </div>
    </el-card>

    <!-- ==================== 执行详情抽屉 ==================== -->
    <el-drawer v-model="drawerVisible" title="执行详情" size="500px" destroy-on-close>
      <template v-if="selectedRow">
        <el-descriptions :column="1" border size="small">
          <el-descriptions-item label="任务名称">{{ selectedRow.taskName }}</el-descriptions-item>
          <el-descriptions-item label="数据源">{{ selectedRow.datasourceName }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="selectedRow.statusTag" size="small">{{ selectedRow.status }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="触发方式">{{ selectedRow.triggerType === 'scheduled' ? '定时触发' : '手动触发' }}</el-descriptions-item>
          <el-descriptions-item label="耗时">{{ selectedRow.duration ? selectedRow.duration + ' 秒' : '-' }}</el-descriptions-item>
          <el-descriptions-item label="同步行数">{{ formatNumber(selectedRow.rowsSynced) }}</el-descriptions-item>
          <el-descriptions-item label="开始时间">{{ selectedRow.startedAt }}</el-descriptions-item>
          <el-descriptions-item label="结束时间">{{ selectedRow.endedAt || '-' }}</el-descriptions-item>
          <el-descriptions-item label="执行节点">{{ selectedRow.node || '-' }}</el-descriptions-item>
        </el-descriptions>

        <el-divider />

        <div v-if="selectedRow.errorMessage" class="error-block">
          <el-alert
            :title="selectedRow.errorMessage"
            type="error"
            :closable="false"
            show-icon
          />
        </div>

        <div class="drawer-actions">
          <el-button
            v-if="selectedRow.statusType === 'pending'"
            type="primary"
            size="small"
            :icon="VideoPlay"
            @click="handleTriggerRun"
          >触发执行</el-button>
          <el-button
            v-if="selectedRow.statusType === 'running'"
            type="warning"
            size="small"
            :icon="VideoPause"
            @click="handleStopRun"
          >停止执行</el-button>
        </div>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  TrendCharts, CircleCheck, CircleClose, Timer,
  Search, RefreshRight, VideoPlay, VideoPause,
} from '@element-plus/icons-vue'
import { executionService } from '@/services/execution'
import { use } from 'echarts/core'
import { BarChart, PieChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import VChart from 'vue-echarts'

use([CanvasRenderer, BarChart, PieChart, GridComponent, TooltipComponent, LegendComponent])

// ==================== 统计卡片 ====================
const getToday = () => {
  const d = new Date()
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const statCards = computed(() => [
  {
    label: '今日执行次数',
    value: allRecords.value.filter(r => r.startedAt?.startsWith(getToday())).length,
    icon: TrendCharts,
    bg: '#EFF6FF',
    color: '#1677FF',
  },
  {
    label: '成功率',
    value: computeSuccessRate() + '%',
    icon: CircleCheck,
    bg: '#ECFDF5',
    color: '#52C41A',
  },
  {
    label: '失败任务',
    value: allRecords.value.filter(r => r.statusType === 'fail').length,
    icon: CircleClose,
    bg: '#FEF2F2',
    color: '#FF4D4F',
  },
  {
    label: '平均耗时',
    value: computeAvgDuration() + 's',
    icon: Timer,
    bg: '#F0F9FF',
    color: '#0EA5E9',
  },
])

function computeSuccessRate() {
  const today = allRecords.value.filter(r => r.startedAt?.startsWith(getToday()))
  if (today.length === 0) return 0
  const success = today.filter(r => r.statusType === 'success').length
  return ((success / today.length) * 100).toFixed(1)
}

function computeAvgDuration() {
  const withDuration = allRecords.value.filter(r => r.duration)
  if (withDuration.length === 0) return 0
  const sum = withDuration.reduce((a, b) => a + b.duration, 0)
  return (sum / withDuration.length).toFixed(1)
}

// ==================== 趋势数据 ====================
const trendData = ref([])

const trendOption = computed(() => ({
  tooltip: { trigger: 'axis' },
  legend: { data: ['成功', '失败'], bottom: 0 },
  grid: { left: 8, right: 8, top: 8, bottom: 30 },
  xAxis: {
    type: 'category',
    data: trendData.value.map(i => i.date.slice(5)),
    axisLabel: { fontSize: 11 },
  },
  yAxis: { type: 'value', axisLabel: { fontSize: 11 } },
  series: [
    {
      name: '成功', type: 'bar', stack: 'total',
      data: trendData.value.map(i => i.success),
      itemStyle: { color: '#22C55E' }, barMaxWidth: 28,
    },
    {
      name: '失败', type: 'bar', stack: 'total',
      data: trendData.value.map(i => i.failed),
      itemStyle: { color: '#FF4D4F' }, barMaxWidth: 28,
    },
  ],
}))

const todayTotal = computed(() =>
  allRecords.value.filter(r => r.startedAt?.startsWith(getToday())).length
)

const todaySuccessCount = computed(() =>
  allRecords.value.filter(r => r.startedAt?.startsWith(getToday()) && r.statusType === 'success').length
)

const todayFailCount = computed(() =>
  allRecords.value.filter(r => r.startedAt?.startsWith(getToday()) && r.statusType === 'fail').length
)

const pieOption = computed(() => ({
  tooltip: { trigger: 'item' },
  legend: { bottom: 0, itemWidth: 10, itemHeight: 10 },
  series: [{
    type: 'pie', radius: ['50%', '75%'], center: ['50%', '45%'],
    avoidLabelOverlap: false, label: { show: false },
    data: [
      { value: todaySuccessCount.value, name: '成功', itemStyle: { color: '#22C55E' } },
      { value: todayFailCount.value, name: '失败', itemStyle: { color: '#FF4D4F' } },
    ],
  }],
}))

const recentFailures = computed(() =>
  allRecords.value.filter(r => r.statusType === 'fail').slice(0, 5)
)

// ==================== 执行记录 ====================
const allRecords = ref([])

// ==================== 筛选与分页 ====================
const filters = reactive({ search: '', status: '' })
const dateRange = ref(null)
const currentPage = ref(1)
const pageSize = ref(20)
const loading = ref(false)
const hasError = ref(false)

const filteredRecords = computed(() => {
  return allRecords.value.filter(r => {
    if (filters.search) {
      const kw = filters.search.toLowerCase()
      if (!r.taskName.toLowerCase().includes(kw) && !(r.datasourceName || '').toLowerCase().includes(kw)) return false
    }
    if (filters.status && r.statusType !== filters.status) return false
    if (dateRange.value?.length === 2) {
      const start = dateRange.value[0]
      const end = dateRange.value[1]
      const recordDate = r.startedAt?.slice(0, 10)
      if (!recordDate || recordDate < start || recordDate > end) return false
    }
    return true
  })
})

const filteredTotal = computed(() => filteredRecords.value.length)

const paginatedRecords = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return filteredRecords.value.slice(start, start + pageSize.value)
})

// ==================== 操作 ====================
const handleSearch = () => {
  currentPage.value = 1
}

const handleReset = () => {
  filters.search = ''
  filters.status = ''
  dateRange.value = null
  currentPage.value = 1
}

const handleRefresh = () => {
  loadData()
}

function formatNumber(val) {
  if (val == null || val === 0) return '-'
  return Number(val).toLocaleString()
}

const mapRecord = (r) => ({
  id: r.id,
  taskName: r.task_name,
  datasourceName: r.datasource_name || '-',
  status: r.status === 'success' ? '成功' : r.status === 'failed' ? '失败' : r.status === 'running' ? '运行中' : '待执行',
  statusType: r.status === 'success' ? 'success' : r.status === 'failed' ? 'fail' : r.status === 'running' ? 'running' : 'pending',
  statusTag: r.status === 'success' ? 'success' : r.status === 'failed' ? 'danger' : r.status === 'running' ? '' : 'info',
  triggerType: r.trigger_type,
  duration: r.duration_seconds || 0,
  rowsSynced: r.rows_synced || 0,
  startedAt: r.started_at || '',
  endedAt: r.finished_at || '',
  node: r.node || '-',
  errorMessage: r.error_message || '',
})

const loadData = async () => {
  loading.value = true
  hasError.value = false
  try {
    const [trendsRes, listRes] = await Promise.all([
      executionService.getTrends({ days: 7 }),
      executionService.list({ page: 1, page_size: 200 })
    ])
    trendData.value = trendsRes.items || []
    allRecords.value = (listRes.items || []).map(mapRecord)
  } catch (e) {
    hasError.value = true
  } finally {
    loading.value = false
  }
}

// ==================== 详情抽屉 ====================
const drawerVisible = ref(false)
const selectedRow = ref(null)

const openDetail = (row) => {
  selectedRow.value = { ...row }
  drawerVisible.value = true
}

const handleTriggerRun = async () => {
  try {
    await ElMessageBox.confirm('确定要触发执行吗？', '触发确认', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info',
    })
    ElMessage.success(`任务「${selectedRow.value.taskName}」已触发执行`)
    drawerVisible.value = false
  } catch { /* cancelled */ }
}

const handleStopRun = async () => {
  try {
    await ElMessageBox.confirm('确定要停止当前执行吗？', '停止确认', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })
    ElMessage.success(`任务「${selectedRow.value.taskName}」已停止`)
    drawerVisible.value = false
  } catch { /* cancelled */ }
}

onMounted(() => {
  loadData()
})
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
  margin-bottom: 12px;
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

.stat-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 12px;
}

.stat-item {
  border: 1px solid #e5e7eb;
}

.stat-item :deep(.el-card__body) {
  padding: 12px 16px;
}

.stat-inner {
  display: flex;
  align-items: center;
  gap: 10px;
}

.stat-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-number {
  font-size: 20px;
  font-weight: 700;
  color: #1f2937;
  line-height: 1;
}

.stat-label {
  font-size: 11px;
  color: #86909C;
  margin-top: 2px;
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

.search-bar {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

.charts-row {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.chart-card {
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  background: #fff;
  padding: 12px;
  box-shadow: 0 1px 2px rgba(0,0,0,.03);
}

.chart-main {
  flex: 1;
  min-width: 0;
}

.chart-side {
  width: 340px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.chart-title {
  font-size: 13px;
  font-weight: 600;
  color: #1D2129;
  margin: 0 0 8px 0;
}

.chart-pie {
  flex: 1;
}

.chart-failures {
  flex: 1;
}

/* ==================== 失败列表 ==================== */
.failure-list {
  max-height: 200px;
  overflow-y: auto;
}

.failure-item {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  border-bottom: 1px solid #F2F3F5;
  font-size: 12px;
}

.failure-name {
  font-weight: 500;
  color: #1D2129;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 140px;
}

.failure-reason {
  color: #F53F3F;
  margin-left: 8px;
  text-align: right;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 180px;
}

.search-input {
  width: 260px;
  flex-shrink: 0;
}

.filter-select {
  width: 130px;
  flex-shrink: 0;
}

.filter-date {
  width: 260px;
  flex-shrink: 0;
}

/* ==================== 错误态 ==================== */
.error-card {
  border-radius: 8px;
  border: 1px solid #EBEEF5;
}

.error-card :deep(.el-card__body) {
  padding: 0;
}

/* ==================== 表格 ==================== */
.trigger-text {
  font-size: 12px;
  color: #86909C;
}

.table-footer {
  display: flex;
  justify-content: flex-end;
  padding: 8px 0;
}

/* ==================== 详情抽屉 ==================== */
.error-block {
  margin-bottom: 12px;
}

.drawer-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}

/* ==================== 响应式 ==================== */
@media (max-width: 1200px) {
  .stat-cards {
    grid-template-columns: repeat(2, 1fr);
  }

  .charts-row {
    flex-direction: column;
  }

  .chart-side {
    width: 100%;
    flex-direction: row;
  }

  .chart-pie,
  .chart-failures {
    flex: 1;
  }
}

@media (max-width: 768px) {
  .stat-cards {
    grid-template-columns: 1fr;
  }

  .chart-side {
    flex-direction: column;
  }

  .search-input,
  .filter-date {
    width: 100%;
  }
}
</style>
