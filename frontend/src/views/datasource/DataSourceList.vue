<template>
  <div class="ds-list">
    <!-- 搜索栏 -->
    <div class="search-bar">
      <el-input
        v-model="filters.search"
        placeholder="搜索名称或主机地址"
        clearable
        class="search-input"
        @input="onSearchInput"
        @clear="onSearchInput"
      >
        <template #prefix>
          <el-icon><Search /></el-icon>
        </template>
      </el-input>

      <el-select v-model="filters.type" placeholder="全部类型" clearable class="filter-select" @change="onFilterChange">
        <el-option
          v-for="t in TYPE_OPTIONS"
          :key="t.value"
          :label="t.label"
          :value="t.value"
        />
      </el-select>

      <el-select v-model="filters.status" placeholder="全部状态" clearable class="filter-select" @change="onFilterChange">
        <el-option
          v-for="s in STATUS_OPTIONS"
          :key="s.value"
          :label="s.label"
          :value="s.value"
        />
      </el-select>

      <el-button @click="handleReset">重置</el-button>
    </div>

    <!-- 操作栏 -->
    <div class="action-bar">
      <el-button type="primary" @click="openCreate" v-if="hasPermission(PERMISSIONS.DATASOURCE_CREATE)">
        <el-icon><Plus /></el-icon> 新建数据源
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
        class="ds-table"
        row-class-name="ds-row"
        @row-click="openDetail"
        empty-text="暂无数据，点击上方「新建数据源」添加"
      >
        <el-table-column prop="name" label="名称" min-width="160">
          <template #default="{ row }">
            <span class="ds-name">{{ row.name }}</span>
          </template>
        </el-table-column>

        <el-table-column prop="type" label="类型" width="120">
          <template #default="{ row }">
            <el-tag size="small" type="info" effect="plain">{{ row.type }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column label="主机地址" min-width="180">
          <template #default="{ row }">
            <code class="host-text">{{ row.host }}:{{ row.port }}</code>
          </template>
        </el-table-column>

        <el-table-column prop="database" label="库名" width="130">
          <template #default="{ row }">
            {{ row.database || '-' }}
          </template>
        </el-table-column>

        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <StatusTag :status="row.status" />
          </template>
        </el-table-column>

        <el-table-column label="创建时间" width="150">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click.stop="openEdit(row)" v-if="hasPermission(PERMISSIONS.DATASOURCE_UPDATE)">编辑</el-button>
            <el-button link type="primary" size="small" @click.stop="handleTest(row)">测试</el-button>
            <el-button link type="danger" size="small" @click.stop="handleDelete(row)" v-if="hasPermission(PERMISSIONS.DATASOURCE_DELETE)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <AppPagination v-model:page="pagination.page" v-model:page-size="pagination.pageSize" :total="total" @change="onPageChange" />
    </template>

    <!-- 表单弹窗 -->
    <DataSourceFormDialog
      v-model="dialogVisible"
      :mode="dialogMode"
      :initial-data="selectedRow"
      @submit="onFormSubmit"
    />

    <!-- 详情抽屉 -->
    <DataSourceDetailDrawer
      v-model="drawerVisible"
      :data="selectedRow"
      :test-loading="testLoading"
      @edit="onDrawerEdit"
      @test="onDrawerTest"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import { dataSourceService } from '@/services'
import { debounce } from '@/utils'
import { formatDateTime } from '@/utils/format'
import { TYPE_OPTIONS, STATUS_OPTIONS } from '@/constants/datasource'
import { PERMISSIONS } from '@/constants/permissions'
import { useAuthStore } from '@/stores/auth'
import StatusTag from '@/components/datasource/StatusTag.vue'
import { useListPage } from '@/composables/useListPage'
import { AppError, AppPagination } from '@/components/common'
import DataSourceFormDialog from '@/components/datasource/DataSourceFormDialog.vue'
import DataSourceDetailDrawer from '@/components/datasource/DataSourceDetailDrawer.vue'

// ==================== 状态 ====================
const auth = useAuthStore()
const { hasPermission } = auth

const page = useListPage({
  fetchApi: dataSourceService.list,
  defaultFilters: { search: '', type: '', status: '' },
  mapParams: ({ filters, pagination }) => ({ page: pagination.page, page_size: pagination.pageSize, ...filters }),
  mapResponse: (res) => ({ items: res.items, total: res.total }),
})
const { list, total, loading, error, filters, pagination, fetchList, resetFilters, onPageChange, onSearch } = page

// 弹窗 & 抽屉
const dialogVisible = ref(false)
const dialogMode = ref('create')
const selectedRow = ref(null)
const drawerVisible = ref(false)
const testLoading = ref(false)

// search + filter
const onSearchInput = debounce(() => { pagination.page = 1; fetchList() }, 300)
function onFilterChange() { pagination.page = 1; fetchList() }
function handleReset() { resetFilters() }

async function doCreate(data) { await dataSourceService.create(data) }
async function doUpdate(id, data) { await dataSourceService.update(id, data) }
async function doDelete(id) { await dataSourceService.delete(id) }

// ---- 新建/编辑 ----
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
    await doCreate(formData)
  } else {
    await doUpdate(selectedRow.value.id, formData)
  }
  fetchList()
}

// ---- 详情 Drawer ----
function openDetail(row) {
  selectedRow.value = { ...row }
  drawerVisible.value = true
}

function onDrawerEdit(id) {
  drawerVisible.value = false
  const row = list.value.find(r => r.id === id)
  if (row) openEdit(row)
}

async function onDrawerTest(id) {
  testLoading.value = true
  try {
    const res = await dataSourceService.testConnection(id)
    ElMessage.success(res?.message || '连接测试通过')
  } catch (e) {
    // handled by interceptor
  } finally {
    testLoading.value = false
  }
}

// ---- 测试连接 ----
async function handleTest(row) {
  testLoading.value = true
  try {
    const res = await dataSourceService.testConnection(row.id)
    ElMessage.success(res?.message || '连接测试通过')
  } catch (e) {
    // handled by interceptor
  } finally {
    testLoading.value = false
  }
}

// ---- 删除 ----
async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(
      `确定要删除「${row.name}」吗？删除后不可恢复。`,
      '删除确认',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    await doDelete(row.id)
    ElMessage.success('删除成功')
    fetchList()
  } catch (e) {
    if (e !== 'cancel') { /* error handled by interceptor */ }
  }
}

onMounted(() => {
  fetchList()
})
</script>

<style scoped>
.ds-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 搜索栏 */
.search-bar {
  display: flex;
  gap: 12px;
  align-items: center;
  flex-wrap: wrap;
}

.search-input {
  width: 280px;
  flex-shrink: 0;
}

.filter-select {
  width: 150px;
  flex-shrink: 0;
}

/* 操作栏 */
.action-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.total-hint {
  font-size: 13px;
  color: #9CA3AF;
}

/* 错误态 */
.error-card {
  background: #FFFFFF;
  border-radius: 12px;
  padding: 40px;
}

/* 表格 */
.ds-table {
  border-radius: 8px;
  overflow: hidden;
}

.ds-name {
  font-weight: 500;
  color: #1F2937;
}

.host-text {
  font-size: 13px;
  background: #F3F4F6;
  padding: 2px 8px;
  border-radius: 4px;
  color: #374151;
}

.ds-row {
  cursor: pointer;
}

/* 分页 */
.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  padding-top: 8px;
}

/* 响应式 */
@media (max-width: 768px) {
  .search-input { width: 100%; }
  .filter-select { width: 120px; flex: unset; }
}
</style>
