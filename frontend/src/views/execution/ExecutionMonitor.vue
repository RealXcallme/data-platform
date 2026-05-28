<template>
  <div class="page-container">
    <div class="page-header">
      <h1>执行监控</h1>
      <p>实时监控任务执行状态、统计成功率和耗时分布</p>
    </div>

    <div class="stat-cards">
      <div class="stat-card">
        <div class="stat-card-icon primary"><el-icon :size="24"><TrendCharts /></el-icon></div>
        <div class="stat-card-body">
          <div class="stat-card-value">{{ stats.today_total }}</div>
          <div class="stat-card-label">今日执行次数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-card-icon success"><el-icon :size="24"><CircleCheck /></el-icon></div>
        <div class="stat-card-body">
          <div class="stat-card-value">{{ stats.success_rate }}%</div>
          <div class="stat-card-label">成功率</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-card-icon danger"><el-icon :size="24"><CircleClose /></el-icon></div>
        <div class="stat-card-body">
          <div class="stat-card-value">{{ stats.today_failed }}</div>
          <div class="stat-card-label">失败任务</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-card-icon info"><el-icon :size="24"><Timer /></el-icon></div>
        <div class="stat-card-body">
          <div class="stat-card-value">{{ stats.avg_duration_seconds }}s</div>
          <div class="stat-card-label">平均耗时</div>
        </div>
      </div>
    </div>

    <div class="charts-row">
      <div class="chart-card chart-main">
        <h4 class="chart-title">最近 {{ trends.days }} 日执行趋势</h4>
        <v-chart :option="trendOption" autoresize style="height:220px" v-if="trends.items.length" />
        <el-empty v-else description="暂无趋势数据" :image-size="80" />
      </div>
      <div class="chart-side">
        <div class="chart-card chart-pie">
          <h4 class="chart-title">成功/失败占比</h4>
          <v-chart :option="pieOption" autoresize style="height:130px" v-if="stats.today_total > 0" />
          <el-empty v-else description="今日无数据" :image-size="60" />
        </div>
        <div class="chart-card chart-failures">
          <h4 class="chart-title">最近失败</h4>
          <div v-if="stats.recent_failures?.length" class="failure-list">
            <div v-for="f in stats.recent_failures" :key="f.id" class="failure-item">
              <span class="failure-name">{{ f.task_name }}</span>
              <span class="failure-reason">{{ f.error_message || '未知错误' }}</span>
            </div>
          </div>
          <el-empty v-else description="无失败记录" :image-size="60" />
        </div>
      </div>
    </div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="search-bar">
          <el-input v-model="filters.search" placeholder="搜索任务/数据源" clearable class="search-input" @input="onSearch" @clear="onSearch">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <el-select v-model="filters.status" placeholder="全部状态" clearable class="filter-select" @change="onFilterChange">
            <el-option v-for="s in RUN_STATUS_OPTIONS" :key="s.value" :label="s.label" :value="s.value" />
          </el-select>
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="-"
            start-placeholder="开始"
            end-placeholder="结束"
            value-format="YYYY-MM-DD"
            class="filter-date"
            @change="onFilterChange"
          />
          <el-button @click="handleReset">重置</el-button>
        </div>
      </template>

      <div v-if="listError" class="error-card">
        <el-result icon="error" title="加载失败" :sub-title="listError">
          <template #extra><el-button type="primary" @click="fetchList">重试</el-button></template>
        </el-result>
      </div>

      <template v-else>
        <el-table v-loading="listLoading" :data="list" stripe class="em-table" @row-click="openDetail">
          <el-table-column prop="task_name" label="任务名称" min-width="160" />
          <el-table-column label="数据源" width="140">
            <template #default="{ row }">{{ row.datasource_name || '-' }}</template>
          </el-table-column>
          <el-table-column label="状态" width="80">
            <template #default="{ row }">
              <el-tag :type="runTag(row.status)" size="small">{{ runLabel(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="触发" width="70">
            <template #default="{ row }">
              <span class="trigger-text">{{ row.trigger_type === 'scheduled' ? '定时' : '手动' }}</span>
            </template>
          </el-table-column>
          <el-table-column label="耗时" width="80">
            <template #default="{ row }">{{ row.duration_seconds ? row.duration_seconds + 's' : '-' }}</template>
          </el-table-column>
          <el-table-column label="行数" width="90">
            <template #default="{ row }">{{ row.rows_synced?.toLocaleString() || '-' }}</template>
          </el-table-column>
          <el-table-column label="时间" width="150">
            <template #default="{ row }">{{ formatDateTime(row.started_at) }}</template>
          </el-table-column>
        </el-table>

        <div class="pagination-wrap" v-if="total > 0">
          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.pageSize"
            :total="total"
            :page-sizes="[10, 20, 50]"
            layout="total, sizes, prev, pager, next"
            @change="fetchList"
          />
        </div>
      </template>
    </el-card>

    <ExecutionDetailDrawer v-model="drawerVisible" :data="selectedRow" />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, TrendCharts, CircleCheck, CircleClose, Timer } from '@element-plus/icons-vue'
import { use } from 'echarts/core'
import { BarChart, PieChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import VChart from 'vue-echarts'
import { executionService } from '@/services'
import { debounce } from '@/utils'
import { formatDateTime } from '@/utils/format'
import { RUN_STATUS_MAP, RUN_STATUS_OPTIONS } from '@/constants/execution'
import ExecutionDetailDrawer from '@/components/execution/ExecutionDetailDrawer.vue'

use([CanvasRenderer, BarChart, PieChart, GridComponent, TooltipComponent, LegendComponent])

const stats = reactive({
  today_total: 0, today_success: 0, today_failed: 0,
  success_rate: 0, avg_duration_seconds: 0,
  recent_runs: [], recent_failures: [],
})

const trends = reactive({ items: [], days: 7 })

const list = ref([])
const total = ref(0)
const listLoading = ref(false)
const listError = ref(null)

const filters = reactive({ search: '', status: '' })
const dateRange = ref(null)
const pagination = reactive({ page: 1, pageSize: 20 })

const drawerVisible = ref(false)
const selectedRow = ref(null)

async function fetchStats() {
  try {
    const res = await executionService.getStats()
    Object.assign(stats, {
      today_total: res.today_total || 0,
      today_success: res.today_success || 0,
      today_failed: res.today_failed || 0,
      success_rate: res.success_rate || 0,
      avg_duration_seconds: res.avg_duration_seconds || 0,
      recent_runs: res.recent_runs || [],
      recent_failures: res.recent_failures || [],
    })
  } catch { /* handled by interceptor */ }
}

async function fetchTrends() {
  try {
    const res = await executionService.getTrends({ days: 7 })
    trends.items = res.items || []
    trends.days = res.days || 7
  } catch { /* handled by interceptor */ }
}

async function fetchList() {
  listLoading.value = true
  listError.value = null
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
      search: filters.search,
      status: filters.status,
    }
    if (dateRange.value?.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    const res = await executionService.list(params)
    list.value = res.items || []
    total.value = res.total || 0
  } catch (e) {
    listError.value = e?.message || '加载失败'
    list.value = []
  } finally {
    listLoading.value = false
  }
}

const trendOption = computed(() => ({
  tooltip: { trigger: 'axis' },
  legend: { data: ['成功', '失败'], bottom: 0 },
  grid: { left: 8, right: 8, top: 8, bottom: 30 },
  xAxis: { type: 'category', data: trends.items.map(i => i.date.slice(5)), axisLabel: { fontSize: 11 } },
  yAxis: { type: 'value', axisLabel: { fontSize: 11 } },
  series: [
    { name: '成功', type: 'bar', stack: 'total', data: trends.items.map(i => i.success), itemStyle: { color: '#22C55E' }, barMaxWidth: 28 },
    { name: '失败', type: 'bar', stack: 'total', data: trends.items.map(i => i.failed), itemStyle: { color: '#EF4444' }, barMaxWidth: 28 },
  ],
}))

const pieOption = computed(() => ({
  tooltip: { trigger: 'item' },
  legend: { bottom: 0, itemWidth: 10, itemHeight: 10 },
  series: [{
    type: 'pie', radius: ['50%', '75%'], center: ['50%', '45%'], avoidLabelOverlap: false,
    label: { show: false },
    data: [
      { value: stats.today_success, name: '成功', itemStyle: { color: '#22C55E' } },
      { value: stats.today_failed, name: '失败', itemStyle: { color: '#EF4444' } },
    ],
  }],
}))

const onSearch = debounce(() => { pagination.page = 1; fetchList() }, 300)

function onFilterChange() { pagination.page = 1; fetchList() }

function handleReset() {
  filters.search = ''
  filters.status = ''
  dateRange.value = null
  pagination.page = 1
  fetchList()
}

function openDetail(row) { selectedRow.value = { ...row }; drawerVisible.value = true }

function runTag(status) { return RUN_STATUS_MAP[status]?.tagType || 'info' }
function runLabel(status) { return RUN_STATUS_MAP[status]?.label || status }

onMounted(() => {
  fetchStats()
  fetchTrends()
  fetchList()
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

.stat-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  padding: 12px 16px;
  display: flex;
  align-items: center;
  gap: 10px;
  box-shadow: 0 1px 2px rgba(0,0,0,.03);
}

.stat-card-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-card-icon.primary { background: #eff6ff; color: #3b82f6; }
.stat-card-icon.success { background: #ecfdf5; color: #22c55e; }
.stat-card-icon.danger  { background: #fef2f2; color: #ef4444; }
.stat-card-icon.info    { background: #f0f9ff; color: #0ea5e9; }

.stat-card-value {
  font-size: 20px;
  font-weight: 700;
  color: #1f2937;
}

.stat-card-label {
  font-size: 12px;
  color: #6b7280;
  margin-top: 2px;
}

.charts-row {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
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

.chart-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  padding: 12px;
  box-shadow: 0 1px 2px rgba(0,0,0,.03);
}

.chart-title {
  font-size: 12px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 8px 0;
}

.failure-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.failure-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  padding: 6px 0;
  border-bottom: 1px solid #f3f4f6;
}

.failure-item:last-child {
  border-bottom: none;
}

.failure-name {
  color: #374151;
  font-weight: 500;
}

.failure-reason {
  color: #ef4444;
  font-size: 12px;
  max-width: 180px;
  text-align: right;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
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

.search-bar {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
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

.error-card {
  padding: 20px 0;
}

.em-table {
  cursor: pointer;
}

.em-table :deep(.el-table__header th) {
  background: #f9fafb;
  color: #374151;
  font-weight: 600;
  font-size: 13px;
}

.trigger-text {
  font-size: 12px;
  color: #6b7280;
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  padding-top: 16px;
}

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
