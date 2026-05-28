<template>
  <div class="page-container">
    <!-- ==================== 页面标题区 ==================== -->
    <div class="page-header">
      <h1>同步监控</h1>
      <p>管理数据同步任务，监控执行状态与进度</p>
    </div>

    <!-- ==================== 搜索栏 ==================== -->
    <el-card shadow="never" class="section-card">
      <template #header><span class="card-title">筛选</span></template>
      <div class="search-bar">
        <el-input
          v-model="searchForm.keyword"
          placeholder="搜索任务名称或目标源"
          clearable
          class="search-input"
          @clear="handleSearch"
          @keyup.enter="handleSearch"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>

        <el-select
          v-model="searchForm.mode"
          placeholder="同步模式"
          clearable
          class="filter-select"
          @change="handleSearch"
        >
          <el-option label="全量同步" value="full" />
          <el-option label="增量同步" value="incremental" />
        </el-select>

        <el-select
          v-model="searchForm.status"
          placeholder="任务状态"
          clearable
          class="filter-select"
          @change="handleSearch"
        >
          <el-option label="运行中" value="running" />
          <el-option label="已完成" value="success" />
          <el-option label="失败" value="failed" />
          <el-option label="待执行" value="pending" />
          <el-option label="已暂停" value="paused" />
        </el-select>

        <el-button :icon="RefreshRight" @click="handleReset">重置</el-button>
      </div>
    </el-card>

    <!-- ==================== 表格 ==================== -->
    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">同步任务 ({{ filteredTasks.length }})</span>
          <div style="display:flex;gap:8px;align-items:center;">
            <el-button type="primary" :icon="Plus" @click="handleCreate" size="small">
              新建同步任务
            </el-button>
            <el-button :icon="Refresh" circle size="small" @click="handleRefresh" />
          </div>
        </div>
      </template>
      <el-table
        v-loading="loading"
        :data="paginatedTasks"
        stripe
        size="small"
        style="width: 100%; cursor: pointer"
        @row-click="handleDetail"
        empty-text="暂无同步任务，点击上方「新建同步任务」添加"
      >
        <el-table-column prop="name" label="任务名称" min-width="170" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="task-name">{{ row.name }}</span>
          </template>
        </el-table-column>

        <el-table-column prop="source" label="数据源" width="120" />

        <el-table-column prop="target" label="目标表" width="130" />

        <el-table-column label="模式" width="85">
          <template #default="{ row }">
            <el-tag :type="row.mode === 'incremental' ? 'warning' : ''" size="small" effect="plain">
              {{ row.mode === 'incremental' ? '增量' : '全量' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="frequency" label="频次" width="90" />

        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <div class="status-cell">
              <span class="status-dot" :class="'status-' + row.statusType"></span>
              <span class="status-text">{{ row.status }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="进度" width="150">
          <template #default="{ row }">
            <div class="progress-cell">
              <el-progress
                :percentage="row.progress"
                :status="row.progressStatus"
                :stroke-width="6"
                :show-text="false"
                style="flex: 1"
              />
              <span class="progress-num">{{ row.progress }}%</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="lastRun" label="上次执行" width="155" />
        <el-table-column prop="nextRun" label="下次执行" width="155" />

        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click.stop="handleDetail(row)">详情</el-button>
            <el-button link type="primary" size="small" @click.stop="handleEdit(row)">编辑</el-button>
            <el-button link type="primary" size="small" @click.stop="handleExecute(row)">执行</el-button>
            <template v-if="row.statusType === 'running'">
              <el-button link type="warning" size="small" @click.stop="handlePause(row)">暂停</el-button>
            </template>
            <template v-else-if="row.statusType === 'paused'">
              <el-button link type="success" size="small" @click.stop="handleResume(row)">启用</el-button>
            </template>
            <el-button link type="danger" size="small" @click.stop="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="table-footer">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="filteredTasks.length"
          layout="total, sizes, prev, pager, next"
          background
          small
        />
      </div>
    </el-card>

    <!-- ==================== 详情抽屉 ==================== -->
    <el-drawer
      v-model="drawerVisible"
      title="任务详情"
      size="480px"
      destroy-on-close
    >
      <template v-if="selectedTask">
        <el-descriptions :column="1" border size="small">
          <el-descriptions-item label="任务名称">{{ selectedTask.name }}</el-descriptions-item>
          <el-descriptions-item label="数据源">{{ selectedTask.source }}</el-descriptions-item>
          <el-descriptions-item label="目标表">{{ selectedTask.target }}</el-descriptions-item>
          <el-descriptions-item label="同步模式">
            <el-tag :type="selectedTask.mode === 'incremental' ? 'warning' : ''" size="small">
              {{ selectedTask.mode === 'incremental' ? '增量同步' : '全量同步' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <div class="status-cell">
              <span class="status-dot" :class="'status-' + selectedTask.statusType"></span>
              <span>{{ selectedTask.status }}</span>
            </div>
          </el-descriptions-item>
          <el-descriptions-item label="进度">{{ selectedTask.progress }}%</el-descriptions-item>
          <el-descriptions-item label="上次执行">{{ selectedTask.lastRun }}</el-descriptions-item>
          <el-descriptions-item label="下次执行">{{ selectedTask.nextRun }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ selectedTask.createTime }}</el-descriptions-item>
        </el-descriptions>
        <div style="margin-top: 16px; text-align: right">
          <el-button type="primary" size="small" @click="handleEdit(selectedTask); drawerVisible = false">编辑任务</el-button>
        </div>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, RefreshRight, Plus, Refresh } from '@element-plus/icons-vue'
import { syncTaskService } from '@/services/sync'
import { executionService } from '@/services/execution'

// ==================== 搜索条件 ====================
const searchForm = reactive({
  keyword: '',
  mode: '',
  status: '',
})

// ==================== 数据 ====================
const tasks = ref([])
const loading = ref(false)
const execStats = ref({ today_total: 0, today_success: 0, today_failed: 0, success_rate: 0 })
const execTrends = ref([])

const loadTasks = async () => {
  loading.value = true
  try {
    const params = { page: 1, page_size: 100 }
    if (searchForm.status !== '') params.status = searchForm.status
    const res = await syncTaskService.list(params)
    tasks.value = (res.items || []).map(t => {
      let status, statusType, progress, progressStatus
      if (t.status === 'enabled') {
        status = '运行中'
        statusType = 'running'
        progress = 100
        progressStatus = ''
      } else if (t.status === 'paused') {
        status = '已暂停'
        statusType = 'paused'
        progress = 0
        progressStatus = 'warning'
      } else if (t.status === 'failed') {
        status = '失败'
        statusType = 'fail'
        progress = 0
        progressStatus = 'exception'
      } else {
        status = '已停止'
        statusType = 'pending'
        progress = 0
        progressStatus = ''
      }
      return {
        id: t.id,
        name: t.name,
        source: t.datasource_name || '-',
        target: t.target_table || '-',
        mode: t.mode,
        frequency: t.frequency || t.cron_expression || '-',
        status,
        statusType,
        progress,
        progressStatus,
        lastRun: t.last_run_at || '-',
        nextRun: t.next_run_at || '-',
        createTime: t.created_at || '-'
      }
    })
  } catch (e) {
    ElMessage.error('加载任务失败')
  } finally {
    loading.value = false
  }
}

const loadExecStats = async () => {
  try {
    const res = await executionService.getStats()
    execStats.value = res
  } catch (e) { /* silent */ }
}

const loadExecTrends = async () => {
  try {
    const res = await executionService.getTrends({ days: 7 })
    execTrends.value = res.items || []
  } catch (e) { /* silent */ }
}

// ==================== 过滤与分页 ====================
const currentPage = ref(1)
const pageSize = ref(10)

const filteredTasks = computed(() => {
  return tasks.value.filter(t => {
    if (searchForm.keyword && !t.name.includes(searchForm.keyword) && !t.target.includes(searchForm.keyword)) return false
    if (searchForm.mode && t.mode !== searchForm.mode) return false
    if (searchForm.status && t.statusType !== searchForm.status) return false
    return true
  })
})

const paginatedTasks = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return filteredTasks.value.slice(start, start + pageSize.value)
})

// ==================== 操作 ====================
const handleSearch = () => {
  currentPage.value = 1
}

const handleReset = () => {
  searchForm.keyword = ''
  searchForm.mode = ''
  searchForm.status = ''
  currentPage.value = 1
}

const handleRefresh = () => {
  loadTasks()
  loadExecStats()
  loadExecTrends()
}

const handleCreate = () => {
  ElMessage.info('请在同步任务配置页面创建')
}

const drawerVisible = ref(false)
const selectedTask = ref(null)

const handleDetail = (row) => {
  selectedTask.value = row
  drawerVisible.value = true
}

const handleEdit = (row) => {
  ElMessage.info('请在同步任务配置页面编辑')
}

const handleExecute = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要执行「${row.name}」吗？`, '执行确认', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info',
    })
    await syncTaskService.execute(row.id)
    ElMessage.success('任务已触发执行')
    loadTasks()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('执行失败')
  }
}

const handlePause = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要暂停「${row.name}」吗？`, '暂停确认', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await syncTaskService.disable(row.id)
    ElMessage.success('已暂停')
    loadTasks()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('操作失败')
  }
}

const handleResume = async (row) => {
  try {
    await syncTaskService.enable(row.id)
    ElMessage.success('已启用')
    loadTasks()
  } catch (e) {
    ElMessage.error('操作失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除「${row.name}」吗？`, '删除确认', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await syncTaskService.delete(row.id)
    ElMessage.success('删除成功')
    loadTasks()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

onMounted(() => {
  loadTasks()
  loadExecStats()
  loadExecTrends()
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
  margin-bottom: 20px;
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

.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

/* ==================== 搜索栏 ==================== */
.search-bar {
  display: flex;
  gap: 12px;
  align-items: center;
  flex-wrap: wrap;
}

.search-input {
  width: 260px;
  flex-shrink: 0;
}

.filter-select {
  width: 140px;
  flex-shrink: 0;
}

/* ==================== 搜索栏 ==================== */
.task-name {
  font-weight: 500;
  color: #1D2129;
}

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

.status-dot.status-running {
  background: #1677FF;
  animation: pulse 1.5s ease-in-out infinite;
}

.status-dot.status-success {
  background: #52C41A;
}

.status-dot.status-fail {
  background: #FF4D4F;
}

.status-dot.status-pending {
  background: #D9D9D9;
}

.status-dot.status-paused {
  background: #E6A23C;
}

.status-text {
  font-size: 13px;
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

.progress-num {
  font-size: 12px;
  color: #86909C;
  width: 34px;
  text-align: right;
  flex-shrink: 0;
}

/* ==================== 分页 ==================== */
.table-footer {
  display: flex;
  justify-content: flex-end;
  padding: 8px 0;
}

/* ==================== 响应式 ==================== */
@media (max-width: 768px) {
  .search-input {
    width: 100%;
  }

  .filter-select {
    width: 120px;
  }
}
</style>
