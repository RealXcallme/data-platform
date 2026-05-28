<template>
  <div class="st-list">
    <!-- 搜索栏 -->
    <div class="search-bar">
      <el-input
        v-model="filters.search"
        placeholder="搜索名称或目标表"
        clearable
        class="search-input"
        @input="onSearchInput"
        @clear="onSearchInput"
      >
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>

      <el-select v-model="filters.mode" placeholder="全部模式" clearable class="filter-select" @change="onFilterChange">
        <el-option v-for="m in MODE_OPTIONS" :key="m.value" :label="m.label" :value="m.value" />
      </el-select>

      <el-select v-model="filters.status" placeholder="全部状态" clearable class="filter-select" @change="onFilterChange">
        <el-option v-for="s in STATUS_OPTIONS" :key="s.value" :label="s.label" :value="s.value" />
      </el-select>

      <el-button @click="handleReset">重置</el-button>
    </div>

    <!-- 操作栏 -->
    <div class="action-bar">
      <el-button type="primary" @click="openCreate" v-if="hasPermission(PERMISSIONS.SYNC_CREATE)">
        <el-icon><Plus /></el-icon> 新建同步任务
      </el-button>
      <span class="total-hint" v-if="total > 0">共 {{ total }} 条</span>
    </div>

    <AppError v-if="error" :error="error" @retry="fetchList" />

    <!-- 表格 -->
    <template v-else>
      <el-table
        v-loading="loading"
        :data="list"
        stripe
        class="st-table"
        @row-click="openDetail"
        empty-text="暂无同步任务，点击上方「新建同步任务」添加"
      >
        <el-table-column prop="name" label="任务名称" min-width="160">
          <template #default="{ row }"><span class="st-name">{{ row.name }}</span></template>
        </el-table-column>

        <el-table-column label="数据源" width="140">
          <template #default="{ row }">
            <span class="ds-link">{{ row.datasource_name || '-' }}</span>
          </template>
        </el-table-column>

        <el-table-column label="模式" width="90">
          <template #default="{ row }">
            <el-tag size="small" :type="row.mode === 'incremental' ? 'warning' : ''" effect="plain">
              {{ row.mode === 'incremental' ? '增量' : '全量' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="target_table" label="目标表" width="130">
          <template #default="{ row }">{{ row.target_table }}</template>
        </el-table-column>

        <el-table-column label="频次" width="90">
          <template #default="{ row }">{{ freqShort(row.frequency) }}</template>
        </el-table-column>

        <el-table-column label="状态" width="90">
          <template #default="{ row }"><SyncStatusTag :status="row.status" /></template>
        </el-table-column>

        <el-table-column label="最近执行" width="150">
          <template #default="{ row }">{{ formatDateTime(row.last_run_at) }}</template>
        </el-table-column>

        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <template v-if="(row.status === 'paused' || row.status === 'failed') && hasPermission(PERMISSIONS.SYNC_ENABLE)">
              <el-button link type="success" size="small" @click.stop="handleToggle(row)">启用</el-button>
            </template>
            <template v-else-if="hasPermission(PERMISSIONS.SYNC_ENABLE)">
              <el-button link type="warning" size="small" @click.stop="handleToggle(row)">暂停</el-button>
            </template>
            <el-button link type="primary" size="small" @click.stop="openEdit(row)" v-if="hasPermission(PERMISSIONS.SYNC_UPDATE)">编辑</el-button>
            <el-button link type="primary" size="small" @click.stop="handleExecute(row)" v-if="hasPermission(PERMISSIONS.SYNC_EXECUTE)">执行</el-button>
            <el-button link type="danger" size="small" @click.stop="handleDelete(row)" v-if="hasPermission(PERMISSIONS.SYNC_DELETE)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <AppPagination v-model:page="pagination.page" v-model:page-size="pagination.pageSize" :total="total" @change="fetchList" />
    </template>

    <SyncTaskFormDialog
      v-model="dialogVisible"
      :mode="dialogMode"
      :initial-data="selectedRow"
      @submit="onFormSubmit"
    />

    <SyncTaskDetailDrawer
      ref="drawerRef"
      v-model="drawerVisible"
      :data="selectedRow"
      @edit="onDrawerEdit"
      @execute="onDrawerExecute"
      @toggle="onDrawerToggle"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import { syncTaskService } from '@/services'
import { debounce } from '@/utils'
import { formatDateTime } from '@/utils/format'
import { MODE_OPTIONS, STATUS_OPTIONS, FREQUENCY_OPTIONS } from '@/constants/sync'
import { PERMISSIONS } from '@/constants/permissions'
import { useAuthStore } from '@/stores/auth'
import { useListPage } from '@/composables/useListPage'
import { AppError, AppPagination } from '@/components/common'
import SyncStatusTag from '@/components/sync/SyncStatusTag.vue'
import SyncTaskFormDialog from '@/components/sync/SyncTaskFormDialog.vue'
import SyncTaskDetailDrawer from '@/components/sync/SyncTaskDetailDrawer.vue'

// ==================== 状态 ====================
const auth = useAuthStore()
const { hasPermission } = auth

const page = useListPage({
  fetchApi: syncTaskService.list,
  defaultFilters: { search: '', mode: '', status: '' },
  mapParams: ({ filters, pagination }) => ({ page: pagination.page, page_size: pagination.pageSize, ...filters }),
  mapResponse: (res) => ({ items: res.items, total: res.total }),
})
const { list, total, loading, error, filters, pagination, fetchList, resetFilters, onPageChange, onSearch } = page

const dialogVisible = ref(false)
const dialogMode = ref('create')
const selectedRow = ref(null)
const drawerVisible = ref(false)
const drawerRef = ref(null)

const onSearchInput = debounce(() => { pagination.page = 1; fetchList() }, 300)
function onFilterChange() { pagination.page = 1; fetchList() }
function handleReset() { resetFilters() }

function openCreate() {
  dialogMode.value = 'create'
  selectedRow.value = null
  dialogVisible.value = true
}

function openEdit(row) {
  dialogMode.value = 'edit'
  selectedRow.value = { ...row }
  dialogVisible.value = true
}

async function onFormSubmit(formData) {
  if (dialogMode.value === 'create') {
    await syncTaskService.create(formData)
    ElMessage.success('创建成功')
  } else {
    await syncTaskService.update(selectedRow.value.id, formData)
    ElMessage.success('修改成功')
  }
  fetchList()
}

function openDetail(row) {
  selectedRow.value = { ...row }
  drawerVisible.value = true
}

function onDrawerEdit(id) {
  drawerVisible.value = false
  const row = list.value.find(r => r.id === id)
  if (row) openEdit(row)
}

async function onDrawerExecute(id) {
  await doExecute(id)
  if (drawerRef.value) drawerRef.value.fetchHistory()
}

async function onDrawerToggle(id) {
  const row = list.value.find(r => r.id === id)
  if (!row) return
  if (row.status === 'enabled') {
    await syncTaskService.disable(id)
    ElMessage.success('已暂停')
  } else {
    await syncTaskService.enable(id)
    ElMessage.success('已启用')
  }
  fetchList()
}

async function handleToggle(row) {
  if (row.status === 'enabled') {
    await syncTaskService.disable(row.id)
    ElMessage.success('已暂停')
  } else {
    await syncTaskService.enable(row.id)
    ElMessage.success('已启用')
  }
  fetchList()
}

async function doExecute(id) {
  const res = await syncTaskService.execute(id)
  const rows = res.rows_synced?.toLocaleString() || '?'
  const dur = res.duration_seconds ? `${res.duration_seconds}s` : '?'
  ElMessage.success(`执行完成 — 同步 ${rows} 行，耗时 ${dur}`)
}

async function handleExecute(row) {
  await doExecute(row.id)
  fetchList()
  if (drawerVisible.value && selectedRow.value?.id === row.id && drawerRef.value) {
    drawerRef.value.fetchHistory()
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(
      `确定要删除「${row.name}」吗？`,
      '删除确认',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    await syncTaskService.delete(row.id)
    ElMessage.success('删除成功')
    fetchList()
  } catch (e) {
    if (e !== 'cancel') { /* handled by interceptor */ }
  }
}

function freqShort(v) {
  return FREQUENCY_OPTIONS.find(f => f.value === v)?.label || v
}

onMounted(() => fetchList())
</script>

<style scoped>
.st-list { display: flex; flex-direction: column; gap: 16px; }

.search-bar { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
.search-input { width: 280px; flex-shrink: 0; }
.filter-select { width: 140px; flex-shrink: 0; }

.action-bar { display: flex; align-items: center; justify-content: space-between; }
.total-hint { font-size: 13px; color: #9CA3AF; }

.error-card { background: #FFFFFF; border-radius: 12px; padding: 40px; }

.st-table { border-radius: 8px; overflow: hidden; cursor: pointer; }
.st-name { font-weight: 500; color: #1F2937; }
.ds-link { color: #2563EB; font-size: 13px; }

.pagination-wrap { display: flex; justify-content: flex-end; padding-top: 8px; }

@media (max-width: 768px) {
  .search-input { width: 100%; }
  .filter-select { width: 120px; }
}
</style>
