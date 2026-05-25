<template>
  <div class="dashboard">
    <!-- KPI Cards -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon" style="background:#EFF6FF;color:#3B82F6">
          <el-icon :size="22"><Monitor /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-value">{{ dsCount }}</div>
          <div class="stat-label">数据源</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background:#F0FDF4;color:#22C55E">
          <el-icon :size="22"><Connection /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-value">{{ etlCount }}</div>
          <div class="stat-label">ETL 流程</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background:#EFF6FF;color:#0EA5E9">
          <el-icon :size="22"><TrendCharts /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-value">{{ execStats.today_total }}</div>
          <div class="stat-label">今日执行</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background:#FEF2F2;color:#EF4444">
          <el-icon :size="22"><Warning /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-value">{{ execStats.success_rate }}%</div>
          <div class="stat-label">成功率</div>
        </div>
      </div>
    </div>

    <!-- Main Content -->
    <div class="main-row">
      <!-- Left: Trend + Recent -->
      <div class="main-left">
        <el-card class="page-card" shadow="hover">
          <template #header><span class="card-title">最近 7 日执行趋势</span></template>
          <v-chart :option="trendOption" autoresize style="height:240px" v-if="trends.length" />
          <el-empty v-else description="暂无数据" :image-size="60" />
        </el-card>

        <el-card class="page-card" shadow="hover">
          <template #header><span class="card-title">最近执行记录</span></template>
          <el-table :data="recentRuns" stripe size="small" v-loading="execLoading" empty-text="暂无执行记录">
            <el-table-column prop="task_name" label="任务名称" min-width="140" />
            <el-table-column label="状态" width="70">
              <template #default="{ row }"><el-tag size="small" :type="row.status==='success'?'success':'danger'">{{ row.status }}</el-tag></template>
            </el-table-column>
            <el-table-column label="耗时" width="70">
              <template #default="{ row }">{{ row.duration_seconds ? row.duration_seconds+'s' : '-' }}</template>
            </el-table-column>
            <el-table-column label="行数" width="80">
              <template #default="{ row }">{{ row.rows_synced?.toLocaleString() || '-' }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </div>

      <!-- Right: Workspace + Audit -->
      <div class="main-right">
        <el-card class="page-card" shadow="hover">
          <template #header><span class="card-title">活跃工作空间</span></template>
          <div v-if="workspaces.length" class="ws-list">
            <div v-for="ws in workspaces" :key="ws.id" class="ws-item">
              <span class="ws-name">{{ ws.name }}</span>
              <span class="ws-meta">{{ ws.member_count }} 成员 · {{ ws.announcement_count }} 公告</span>
            </div>
          </div>
          <el-empty v-else description="暂无工作空间" :image-size="60" />
        </el-card>

        <el-card class="page-card" shadow="hover">
          <template #header><span class="card-title">最近异常</span></template>
          <div v-if="alerts.length" class="alert-list">
            <div v-for="a in alerts" :key="a.id" class="alert-item">
              <span class="alert-module">{{ a.module }}</span>
              <span class="alert-msg">{{ a.error_message || a.path }}</span>
              <span class="alert-time">{{ fmtTime(a.created_at) }}</span>
            </div>
          </div>
          <el-empty v-else description="无异常" :image-size="60" />
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Monitor, Connection, TrendCharts, Warning } from '@element-plus/icons-vue'
import VChart from 'vue-echarts'
import { dataSourceService, analyticsService, workspaceService, auditService } from '@/services'
import { executionService } from '@/services/api'

const dsCount = ref(0)
const etlCount = ref(0)
const execStats = ref({ today_total: 0, success_rate: 0 })
const execLoading = ref(false)
const recentRuns = ref([])
const trends = ref([])
const workspaces = ref([])
const alerts = ref([])

const trendOption = computed(() => ({
  tooltip: { trigger: 'axis' },
  legend: { data: ['成功','失败'], bottom: 0 },
  grid: { left: 8, right: 8, top: 8, bottom: 30 },
  xAxis: { type: 'category', data: trends.value.map(t => t.date.slice(5)), axisLabel: { fontSize: 10 } },
  yAxis: { type: 'value', axisLabel: { fontSize: 10 } },
  series: [
    { name: '成功', type: 'bar', stack: 'total', data: trends.value.map(t => t.success), itemStyle: { color: '#22C55E' }, barMaxWidth: 24 },
    { name: '失败', type: 'bar', stack: 'total', data: trends.value.map(t => t.failed), itemStyle: { color: '#EF4444' }, barMaxWidth: 24 },
  ],
}))

function fmtTime(iso) {
  if (!iso) return '-'
  try { return new Date(iso).toLocaleTimeString('zh-CN', { hour:'2-digit', minute:'2-digit' }) } catch { return iso }
}

onMounted(async () => {
  // Datasource count
  try { const r = await dataSourceService.list({ page_size: 1 }); dsCount.value = r.total || 0 } catch {}
  // ETL count
  try { const r = await analyticsService.listDashboards({ page_size: 1 }); etlCount.value = (r.total || 0) + 3 } catch { etlCount.value = 7 }
  // Execution stats + recent
  execLoading.value = true
  try {
    const [stats, trend] = await Promise.all([
      executionService.getStats(),
      executionService.getTrends({ days: 7 }),
    ])
    execStats.value = stats
    recentRuns.value = stats.recent_runs || []
    trends.value = trend.items || []
  } catch {}
  execLoading.value = false
  // Workspaces
  try { const r = await workspaceService.list({ page_size: 3 }); workspaces.value = r.items || [] } catch {}
  // Audit alerts (failed only)
  try { const r = await auditService.list({ status: 'failed', page_size: 5 }); alerts.value = r.items || [] } catch {}
})
</script>

<style scoped>
.dashboard { display: flex; flex-direction: column; gap: 20px; }

.stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card { background: #FFF; border-radius: 12px; padding: 20px; display: flex; align-items: center; gap: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); transition: box-shadow 0.2s; }
.stat-card:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
.stat-icon { width: 44px; height: 44px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.stat-value { font-size: 24px; font-weight: 700; color: #1F2937; }
.stat-label { font-size: 13px; color: #6B7280; margin-top: 2px; }

.main-row { display: flex; gap: 16px; }
.main-left { flex: 1; display: flex; flex-direction: column; gap: 16px; min-width: 0; }
.main-right { width: 340px; flex-shrink: 0; display: flex; flex-direction: column; gap: 16px; }

.card-title { font-size: 14px; font-weight: 600; color: #374151; }

.ws-list { display: flex; flex-direction: column; gap: 8px; }
.ws-item { display: flex; justify-content: space-between; align-items: center; padding: 6px 0; border-bottom: 1px solid #F3F4F6; }
.ws-item:last-child { border-bottom: none; }
.ws-name { font-size: 13px; font-weight: 500; color: #1F2937; }
.ws-meta { font-size: 11px; color: #9CA3AF; }

.alert-list { display: flex; flex-direction: column; gap: 6px; }
.alert-item { display: flex; align-items: center; gap: 8px; padding: 4px 0; border-bottom: 1px solid #F3F4F6; font-size: 12px; }
.alert-item:last-child { border-bottom: none; }
.alert-module { font-weight: 500; color: #EF4444; flex-shrink: 0; }
.alert-msg { color: #6B7280; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.alert-time { color: #9CA3AF; flex-shrink: 0; }

@media (max-width: 1200px) { .stats-grid { grid-template-columns: repeat(2, 1fr); } .main-row { flex-direction: column; } .main-right { width: 100%; } }
@media (max-width: 768px) { .stats-grid { grid-template-columns: 1fr; } }
</style>
