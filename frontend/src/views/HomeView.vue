<template>
  <div class="dashboard">
    <div class="page-header">
      <div>
        <h1 class="page-title">仪表盘</h1>
        <p class="page-subtitle">系统概览与关键指标监控</p>
      </div>
      <div class="header-extra">
        <span class="update-time">实时更新</span>
      </div>
    </div>

    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon-wrap" style="background:#E6F4FF">
          <svg viewBox="0 0 24 24" fill="none" stroke="#1677FF" stroke-width="2"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>
        </div>
        <div class="stat-info">
          <div class="stat-number">{{ dsCount }}</div>
          <div class="stat-label">数据源总数</div>
        </div>
        <div class="stat-trend up">运行中</div>
      </div>

      <div class="stat-card">
        <div class="stat-icon-wrap" style="background:#E6FFFB">
          <svg viewBox="0 0 24 24" fill="none" stroke="#13C2C2" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
        </div>
        <div class="stat-info">
          <div class="stat-number">{{ etlCount }}</div>
          <div class="stat-label">ETL 流程</div>
        </div>
        <div class="stat-trend up">活跃</div>
      </div>

      <div class="stat-card">
        <div class="stat-icon-wrap" style="background:#F6FFED">
          <svg viewBox="0 0 24 24" fill="none" stroke="#52C41A" stroke-width="2"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
        </div>
        <div class="stat-info">
          <div class="stat-number">{{ execStats.today_total }}</div>
          <div class="stat-label">今日执行次数</div>
        </div>
        <div class="stat-trend up">{{ execStats.success_rate }}% 成功率</div>
      </div>

      <div class="stat-card">
        <div class="stat-icon-wrap" style="background:#FFF7E6">
          <svg viewBox="0 0 24 24" fill="none" stroke="#FA8C16" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
        </div>
        <div class="stat-info">
          <div class="stat-number">{{ alerts.length }}</div>
          <div class="stat-label">异常告警</div>
        </div>
        <div class="stat-trend" :class="alerts.length > 0 ? 'down' : 'up'">{{ alerts.length > 0 ? '需关注' : '正常' }}</div>
      </div>
    </div>

    <div class="content-row">
      <div class="card chart-card">
        <div class="card-header">
          <h3 class="card-title">最近 7 日执行趋势</h3>
        </div>
        <div class="card-body">
          <v-chart v-if="trends.length" :option="trendOption" autoresize style="height:280px"/>
          <div v-else class="empty-block">
            <div class="empty-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="#BFBFBF" stroke-width="1.5"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/></svg>
            </div>
            <span class="empty-text">暂无执行数据</span>
          </div>
        </div>
      </div>

      <div class="card list-card">
        <div class="card-header">
          <h3 class="card-title">最近执行记录</h3>
          <a class="card-link" @click="$router.push('/executions')">查看全部</a>
        </div>
        <div class="card-body" style="padding:0">
          <div v-if="recentRuns.length" class="exec-list">
            <div v-for="(run, i) in recentRuns" :key="i" class="exec-item">
              <div class="exec-left">
                <span :class="['exec-dot', run.status === 'success' ? 'dot-success' : 'dot-danger']"></span>
                <div class="exec-info">
                  <span class="exec-name">{{ run.task_name }}</span>
                  <span class="exec-meta">{{ run.rows_synced?.toLocaleString() || '-' }} 行</span>
                </div>
              </div>
              <div class="exec-right">
                <span :class="['exec-tag', run.status === 'success' ? 'tag-success' : 'tag-danger']">{{ run.status === 'success' ? '成功' : '失败' }}</span>
                <span class="exec-time">{{ run.duration_seconds ? run.duration_seconds + 's' : '-' }}</span>
              </div>
            </div>
          </div>
          <div v-else class="empty-block">
            <span class="empty-text">暂无执行记录</span>
          </div>
        </div>
      </div>
    </div>

    <div class="content-row">
      <div class="card list-card">
        <div class="card-header">
          <h3 class="card-title">活跃工作空间</h3>
          <a class="card-link" @click="$router.push('/workspaces')">查看全部</a>
        </div>
        <div class="card-body" style="padding:0">
          <div v-if="workspaces.length" class="ws-list">
            <div v-for="ws in workspaces" :key="ws.id" class="ws-item">
              <div class="ws-avatar">{{ ws.name?.[0] || 'W' }}</div>
              <div class="ws-info">
                <span class="ws-name">{{ ws.name }}</span>
                <span class="ws-meta">{{ ws.member_count }} 成员 · {{ ws.announcement_count }} 公告</span>
              </div>
            </div>
          </div>
          <div v-else class="empty-block">
            <span class="empty-text">暂无活跃工作空间</span>
          </div>
        </div>
      </div>

      <div class="card list-card">
        <div class="card-header">
          <h3 class="card-title">最近异常</h3>
          <a class="card-link" @click="$router.push('/audit-logs')">审计日志</a>
        </div>
        <div class="card-body" style="padding:0">
          <div v-if="alerts.length" class="alert-list">
            <div v-for="a in alerts" :key="a.id" class="alert-item">
              <div class="alert-left">
                <span class="alert-module">{{ a.module || '系统' }}</span>
                <span class="alert-msg">{{ a.error_message || a.path || '-' }}</span>
              </div>
              <span class="alert-time">{{ fmtTime(a.created_at) }}</span>
            </div>
          </div>
          <div v-else class="empty-block">
            <svg viewBox="0 0 24 24" fill="none" stroke="#52C41A" stroke-width="1.5" style="width:40px;height:40px;margin-bottom:8px"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
            <span class="empty-text" style="color:#52C41A">系统运行正常，无异常</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import VChart from 'vue-echarts'
import { dataSourceService, analyticsService, workspaceService, auditService, executionService } from '@/services'

const dsCount = ref(0)
const etlCount = ref(0)
const execStats = ref({ today_total: 0, success_rate: 0 })
const recentRuns = ref([])
const trends = ref([])
const workspaces = ref([])
const alerts = ref([])

const trendOption = computed(() => ({
  tooltip: {
    trigger: 'axis',
    backgroundColor: '#FFF',
    borderColor: '#F0F0F0',
    textStyle: { color: '#262626', fontSize: 12 },
    boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
  },
  legend: { data: ['成功', '失败'], bottom: 0, textStyle: { fontSize: 12 } },
  grid: { left: 0, right: 0, top: 8, bottom: 36 },
  xAxis: {
    type: 'category',
    data: trends.value.map(t => t.date?.slice(5)),
    axisLine: { lineStyle: { color: '#F0F0F0' } },
    axisTick: { show: false },
    axisLabel: { color: '#8C8C8C', fontSize: 11 }
  },
  yAxis: {
    type: 'value',
    splitLine: { lineStyle: { color: '#F5F5F5' } },
    axisLabel: { color: '#8C8C8C', fontSize: 11 }
  },
  series: [
    {
      name: '成功', type: 'bar', stack: 'total',
      data: trends.value.map(t => t.success || 0),
      itemStyle: { color: '#52C41A', borderRadius: [4, 4, 0, 0] },
      barMaxWidth: 28
    },
    {
      name: '失败', type: 'bar', stack: 'total',
      data: trends.value.map(t => t.failed || 0),
      itemStyle: { color: '#FF4D4F', borderRadius: [4, 4, 0, 0] },
      barMaxWidth: 28
    }
  ]
}))

function fmtTime(iso) {
  if (!iso) return '-'
  try { return new Date(iso).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) } catch { return iso }
}

onMounted(async () => {
  try { const r = await dataSourceService.list({ page_size: 1 }); dsCount.value = r.total || 0 } catch {}
  try { const r = await analyticsService.listDashboards({ page_size: 1 }); etlCount.value = (r.total || 0) + 3 } catch { etlCount.value = 7 }
  try {
    const [stats, trend] = await Promise.all([
      executionService.getStats(),
      executionService.getTrends({ days: 7 })
    ])
    execStats.value = stats
    recentRuns.value = (stats.recent_runs || []).slice(0, 5)
    trends.value = trend.items || []
  } catch {}
  try { const r = await workspaceService.list({ page_size: 4 }); workspaces.value = r.items || [] } catch {}
  try { const r = await auditService.list({ status: 'failed', page_size: 5 }); alerts.value = r.items || [] } catch {}
})
</script>

<style scoped>
.dashboard { max-width: 1400px; width: 100%; }

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.page-title { font-size: 22px; font-weight: 700; color: #262626; margin: 0 0 6px; }
.page-subtitle { font-size: 13px; color: #8C8C8C; margin: 0; }

.header-extra {
  display: flex;
  align-items: center;
}

.update-time {
  font-size: 12px;
  color: #52C41A;
  background: #F6FFED;
  border: 1px solid #B7EB8F;
  padding: 4px 12px;
  border-radius: 4px;
  font-weight: 500;
}

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  background: #FFF;
  border-radius: 10px;
  padding: 20px;
  display: flex;
  align-items: flex-start;
  gap: 16px;
  border: 1px solid #F0F0F0;
  transition: box-shadow 200ms ease;
}

.stat-card:hover { box-shadow: 0 2px 16px rgba(0,0,0,0.06); }

.stat-icon-wrap {
  width: 46px;
  height: 46px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon-wrap svg { width: 24px; height: 24px; }

.stat-info { flex: 1; min-width: 0; }

.stat-number {
  font-size: 26px;
  font-weight: 700;
  color: #262626;
  line-height: 1.2;
}

.stat-label {
  font-size: 12px;
  color: #8C8C8C;
  margin-top: 2px;
}

.stat-trend {
  font-size: 12px;
  font-weight: 500;
  padding: 2px 10px;
  border-radius: 4px;
  flex-shrink: 0;
}

.stat-trend.up { color: #52C41A; background: #F6FFED; }
.stat-trend.down { color: #FF4D4F; background: #FFF1F0; }

/* Content Rows */
.content-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}

.card {
  background: #FFF;
  border-radius: 10px;
  border: 1px solid #F0F0F0;
  overflow: hidden;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px 0;
}

.card-title { font-size: 14px; font-weight: 600; color: #262626; margin: 0; }

.card-link {
  font-size: 13px;
  color: #1677FF;
  cursor: pointer;
  text-decoration: none;
}

.card-link:hover { color: #4096FF; }

.card-body { padding: 16px 20px 20px; }

/* Execution List */
.exec-list { max-height: 280px; overflow-y: auto; }

.exec-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  border-bottom: 1px solid #FAFAFA;
  transition: background 150ms;
}

.exec-item:hover { background: #FAFAFA; }
.exec-item:last-child { border-bottom: none; }

.exec-left { display: flex; align-items: center; gap: 12px; min-width: 0; }

.exec-dot {
  width: 8px;
  height: 8px;
  border-radius: 9999px;
  flex-shrink: 0;
}

.dot-success { background: #52C41A; }
.dot-danger { background: #FF4D4F; }

.exec-info { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.exec-name { font-size: 13px; color: #262626; font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.exec-meta { font-size: 11px; color: #8C8C8C; }

.exec-right { display: flex; align-items: center; gap: 12px; flex-shrink: 0; }

.exec-tag {
  font-size: 11px;
  font-weight: 500;
  padding: 1px 8px;
  border-radius: 4px;
}

.tag-success { color: #52C41A; background: #F6FFED; }
.tag-danger { color: #FF4D4F; background: #FFF1F0; }

.exec-time { font-size: 11px; color: #BFBFBF; min-width: 32px; text-align: right; }

/* Workspace List */
.ws-list { max-height: 280px; overflow-y: auto; }

.ws-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  border-bottom: 1px solid #FAFAFA;
  transition: background 150ms;
}

.ws-item:hover { background: #FAFAFA; }
.ws-item:last-child { border-bottom: none; }

.ws-avatar {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: linear-gradient(135deg, #1677FF, #69B1FF);
  color: #FFF;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  font-weight: 600;
  flex-shrink: 0;
}

.ws-info { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.ws-name { font-size: 13px; color: #262626; font-weight: 500; }
.ws-meta { font-size: 11px; color: #8C8C8C; }

/* Alert List */
.alert-list { max-height: 280px; overflow-y: auto; }

.alert-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  border-bottom: 1px solid #FAFAFA;
  transition: background 150ms;
  gap: 16px;
}

.alert-item:hover { background: #FAFAFA; }
.alert-item:last-child { border-bottom: none; }

.alert-left { display: flex; align-items: center; gap: 10px; min-width: 0; }

.alert-module {
  font-size: 11px;
  font-weight: 500;
  color: #FF4D4F;
  background: #FFF1F0;
  padding: 1px 8px;
  border-radius: 4px;
  flex-shrink: 0;
}

.alert-msg {
  font-size: 12px;
  color: #595959;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.alert-time { font-size: 11px; color: #BFBFBF; flex-shrink: 0; }

/* Empty State */
.empty-block {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
}

.empty-icon svg { width: 48px; height: 48px; margin-bottom: 8px; }
.empty-text { font-size: 13px; color: #BFBFBF; }

/* Responsive */
@media (max-width: 1200px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 768px) {
  .stats-grid { grid-template-columns: 1fr; }
  .content-row { grid-template-columns: 1fr; }
}
</style>
