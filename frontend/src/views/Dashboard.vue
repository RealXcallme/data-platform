<template>
  <div class="page-container">
    <div class="page-header">
      <h1>仪表盘</h1>
      <p>系统核心指标总览与快捷入口</p>
    </div>

    <!-- ==================== KPI 统计卡片 ==================== -->
    <el-row :gutter="12" class="kpi-row">
      <el-col :xs="12" :sm="6" v-for="card in kpiCards" :key="card.label">
        <el-card shadow="never" class="kpi-card">
          <div class="kpi-inner">
            <div class="kpi-info">
              <div class="kpi-label">{{ card.label }}</div>
              <div class="kpi-value">
                <span class="kpi-number">{{ card.value }}</span>
                <span v-if="card.unit" class="kpi-unit">{{ card.unit }}</span>
              </div>
              <div class="kpi-trend" :class="card.trendType">
                <el-icon :size="14">
                  <CaretTop v-if="card.trendType === 'up'" />
                  <CaretBottom v-else-if="card.trendType === 'down'" />
                </el-icon>
                <span>{{ card.trend }}</span>
                <span class="kpi-trend-label">较昨日</span>
              </div>
            </div>
            <div class="kpi-icon" :style="{ background: card.iconBg }">
              <el-icon :size="24" color="#FFF">
                <component :is="card.icon" />
              </el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- ==================== 中间区域：执行记录 + 告警概览 ==================== -->
    <el-row :gutter="12" class="mid-row">
      <el-col :xs="24" :lg="16">
        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">最近执行记录</span>
              <el-button text type="primary" size="small">查看全部</el-button>
            </div>
          </template>
          <el-table :data="execRecords" stripe size="small" style="width: 100%">
            <el-table-column prop="taskName" label="任务名称" min-width="140" show-overflow-tooltip />
            <el-table-column prop="type" label="类型" width="80">
              <template #default="{ row }">
                <el-tag :type="row.typeTag" size="small">{{ row.type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="90">
              <template #default="{ row }">
                <div class="status-cell">
                  <span class="status-dot" :class="'status-' + row.statusClass"></span>
                  <span>{{ row.status }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="startTime" label="开始时间" width="160" />
            <el-table-column prop="duration" label="耗时" width="80" />
          </el-table>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="8">
        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">告警概览</span>
              <el-button text type="primary" size="small">全部告警</el-button>
            </div>
          </template>
          <div class="alarm-list">
            <div v-for="alarm in alarms" :key="alarm.id" class="alarm-item">
              <div class="alarm-left">
                <span class="alarm-dot" :class="'alarm-' + alarm.level"></span>
                <div class="alarm-info">
                  <div class="alarm-title">{{ alarm.title }}</div>
                  <div class="alarm-time">{{ alarm.time }}</div>
                </div>
              </div>
              <el-tag :type="alarm.tagType" size="small">{{ alarm.levelLabel }}</el-tag>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- ==================== 同步任务状态 ==================== -->
    <el-row :gutter="12" class="bottom-row">
      <el-col :span="24">
        <el-card shadow="never" class="section-card">
          <template #header>
            <div class="card-header">
              <span class="card-title">同步任务状态</span>
              <div class="card-actions">
                <el-radio-group v-model="syncFilter" size="small" @change="filterSyncTasks">
                  <el-radio-button label="all">全部</el-radio-button>
                  <el-radio-button label="running">运行中</el-radio-button>
                  <el-radio-button label="failed">失败</el-radio-button>
                </el-radio-group>
              </div>
            </div>
          </template>
          <el-table :data="filteredSyncTasks" stripe size="small" style="width: 100%">
            <el-table-column prop="name" label="任务名称" min-width="160" show-overflow-tooltip />
            <el-table-column prop="source" label="数据源" width="120" />
            <el-table-column prop="target" label="目标" width="120" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.statusTag" size="small" effect="plain">
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="progress" label="进度" width="160">
              <template #default="{ row }">
                <div class="progress-cell">
                  <el-progress
                    :percentage="row.progress"
                    :status="row.progressStatus"
                    :stroke-width="6"
                    :show-text="false"
                    style="flex:1"
                  />
                  <span class="progress-text">{{ row.progress }}%</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="lastRun" label="上次执行" width="160" />
            <el-table-column prop="nextRun" label="下次执行" width="160" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import {
  Connection, Monitor, CircleCheck, WarningFilled,
  CaretTop, CaretBottom,
} from '@element-plus/icons-vue'

// ==================== KPI 卡片 ====================
const kpiCards = ref([
  {
    label: '数据源总数',
    value: 28,
    unit: '个',
    trend: '+3',
    trendType: 'up',
    icon: Connection,
    iconBg: 'linear-gradient(135deg, #1677FF, #4096FF)',
  },
  {
    label: '同步任务',
    value: 156,
    unit: '条',
    trend: '+12',
    trendType: 'up',
    icon: Monitor,
    iconBg: 'linear-gradient(135deg, #52C41A, #73D13D)',
  },
  {
    label: '今日执行',
    value: 1247,
    unit: '次',
    trend: '+8.5%',
    trendType: 'up',
    icon: CircleCheck,
    iconBg: 'linear-gradient(135deg, #722ED1, #9254DE)',
  },
  {
    label: '活跃告警',
    value: 5,
    unit: '条',
    trend: '-2',
    trendType: 'down',
    icon: WarningFilled,
    iconBg: 'linear-gradient(135deg, #FF4D4F, #FF7875)',
  },
])

// ==================== 执行记录 ====================
const execRecords = ref([
  { taskName: 'MySQL 用户数据全量同步', type: '全量同步', typeTag: '', status: '成功', statusClass: 'success', startTime: '2026-05-27 14:30:00', duration: '2m35s' },
  { taskName: 'MongoDB 日志增量采集', type: '增量同步', typeTag: 'info', status: '运行中', statusClass: 'running', startTime: '2026-05-27 14:28:00', duration: '4m12s' },
  { taskName: 'PostgreSQL 订单表清洗', type: 'ETL', typeTag: 'warning', status: '成功', statusClass: 'success', startTime: '2026-05-27 14:25:00', duration: '8m03s' },
  { taskName: 'Elasticsearch 索引重建', type: '重建', typeTag: 'danger', status: '失败', statusClass: 'fail', startTime: '2026-05-27 14:20:00', duration: '1m47s' },
  { taskName: 'Redis 缓存预热', type: '定时任务', typeTag: 'success', status: '成功', statusClass: 'success', startTime: '2026-05-27 14:15:00', duration: '0m18s' },
])

// ==================== 告警概览 ====================
const alarms = ref([
  { id: 1, title: 'Elasticsearch 索引重建失败', time: '14:20', level: 'error', levelLabel: '严重', tagType: 'danger' },
  { id: 2, title: 'MySQL 连接池使用率超过 80%', time: '14:10', level: 'warning', levelLabel: '警告', tagType: 'warning' },
  { id: 3, title: '磁盘空间不足 15%', time: '13:45', level: 'warning', levelLabel: '警告', tagType: 'warning' },
  { id: 4, title: 'MongoDB 查询延迟超过阈值', time: '13:30', level: 'warning', levelLabel: '警告', tagType: 'warning' },
  { id: 5, title: 'PostgreSQL 慢查询告警', time: '12:15', level: 'info', levelLabel: '提示', tagType: 'info' },
])

// ==================== 同步任务 ====================
const syncFilter = ref('all')

const syncTasks = ref([
  { name: 'MySQL 用户数据 → 数仓 ODS 层', source: 'MySQL-Prod', target: 'Hive-ODS', status: '运行中', statusTag: '', progress: 78, progressStatus: '', lastRun: '2026-05-27 14:00', nextRun: '2026-05-27 15:00' },
  { name: 'MongoDB 行为日志 → Kafka', source: 'MongoDB-Log', target: 'Kafka-Topic', status: '运行中', statusTag: '', progress: 45, progressStatus: '', lastRun: '2026-05-27 13:30', nextRun: '2026-05-27 14:30' },
  { name: 'PostgreSQL 订单 → Elasticsearch', source: 'PG-Orders', target: 'ES-Idx', status: '已完成', statusTag: 'success', progress: 100, progressStatus: 'success', lastRun: '2026-05-27 12:00', nextRun: '2026-05-28 00:00' },
  { name: '文件服务器 CSV → HDFS', source: 'FileServer', target: 'HDFS-Raw', status: '失败', statusTag: 'danger', progress: 32, progressStatus: 'exception', lastRun: '2026-05-27 11:00', nextRun: '2026-05-27 14:00' },
  { name: 'Oracle 财务数据 → 数仓 DWD 层', source: 'Oracle-Fin', target: 'Hive-DWD', status: '待执行', statusTag: 'info', progress: 0, progressStatus: '', lastRun: '2026-05-26 23:00', nextRun: '2026-05-27 23:00' },
  { name: 'API 数据采集 → MongoDB', source: 'REST-API', target: 'MongoDB-Cache', status: '已暂停', statusTag: 'warning', progress: 60, progressStatus: 'warning', lastRun: '2026-05-27 10:00', nextRun: '--' },
])

const filteredSyncTasks = computed(() => {
  if (syncFilter.value === 'all') return syncTasks.value
  if (syncFilter.value === 'running') return syncTasks.value.filter(t => t.status === '运行中')
  if (syncFilter.value === 'failed') return syncTasks.value.filter(t => t.status === '失败')
  return syncTasks.value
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

/* ==================== KPI 卡片 ==================== */
.kpi-row {
  margin: 0;
}

.kpi-card {
  border-radius: 6px;
  box-shadow: 0 1px 2px rgba(0,0,0,.03);
  border: 1px solid #e5e7eb;
  transition: box-shadow 0.2s;
}

.kpi-card:hover {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.kpi-card :deep(.el-card__body) {
  padding: 12px;
}

.kpi-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.kpi-label {
  font-size: 12px;
  color: #86909C;
  margin-bottom: 4px;
}

.kpi-value {
  display: flex;
  align-items: baseline;
  gap: 4px;
  margin-bottom: 6px;
}

.kpi-number {
  font-size: 22px;
  font-weight: 700;
  color: #1D2129;
  line-height: 1;
}

.kpi-unit {
  font-size: 13px;
  color: #86909C;
}

.kpi-trend {
  display: flex;
  align-items: center;
  gap: 2px;
  font-size: 12px;
}

.kpi-trend.up {
  color: #52C41A;
}

.kpi-trend.down {
  color: #52C41A;
}

.kpi-trend-label {
  color: #86909C;
  margin-left: 4px;
}

.kpi-icon {
  width: 38px;
  height: 38px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

/* ==================== 卡片通用 ==================== */
.mid-row,
.bottom-row {
  margin: 0;
}

.section-card {
  margin-bottom: 8px;
  border-radius: 6px;
  box-shadow: 0 1px 2px rgba(0,0,0,.03);
  border: 1px solid #e5e7eb;
  background: #ffffff;
  height: 100%;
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

.card-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* ==================== 状态单元格 ==================== */
.status-cell {
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-dot.status-success {
  background: #52C41A;
}

.status-dot.status-running {
  background: #1677FF;
  animation: pulse 1.5s ease-in-out infinite;
}

.status-dot.status-fail {
  background: #FF4D4F;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

/* ==================== 进度条 ==================== */
.progress-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.progress-text {
  font-size: 12px;
  color: #86909C;
  width: 36px;
  text-align: right;
  flex-shrink: 0;
}

/* ==================== 告警列表 ==================== */
.alarm-list {
  padding: 8px 0;
}

.alarm-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 20px;
  transition: background 0.15s;
}

.alarm-item:hover {
  background: #F7F8FA;
}

.alarm-left {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  min-width: 0;
}

.alarm-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-top: 6px;
  flex-shrink: 0;
}

.alarm-dot.alarm-error {
  background: #FF4D4F;
}

.alarm-dot.alarm-warning {
  background: #FF7D00;
}

.alarm-dot.alarm-info {
  background: #1677FF;
}

.alarm-info {
  min-width: 0;
}

.alarm-title {
  font-size: 13px;
  color: #1D2129;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.alarm-time {
  font-size: 12px;
  color: #86909C;
  margin-top: 2px;
}

/* ==================== 响应式 ==================== */
@media (max-width: 768px) {
  .kpi-row {
    gap: 12px;
  }

  .kpi-card :deep(.el-card__body) {
    padding: 14px;
  }

  .kpi-number {
    font-size: 22px;
  }

  .kpi-icon {
    width: 40px;
    height: 40px;
  }
}
</style>
