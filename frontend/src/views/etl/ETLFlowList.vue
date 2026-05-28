<template>
  <div class="ef-list">
    <div class="search-bar">
      <el-input v-model="filters.search" placeholder="搜索名称或描述" clearable class="search-input" @input="onSearch" @clear="onSearch">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-select v-model="filters.status" placeholder="全部状态" clearable class="filter-select" @change="onFilterChange">
        <el-option v-for="s in STATUS_OPTIONS" :key="s.value" :label="s.label" :value="s.value" />
      </el-select>
      <el-button @click="handleReset">重置</el-button>
    </div>

    <div class="action-bar">
      <el-button type="primary" @click="openCreate" v-if="hasPermission(PERMISSIONS.ETL_CREATE)"><el-icon><Plus /></el-icon> 新建流程</el-button>
      <span class="total-hint" v-if="total > 0">共 {{ total }} 条</span>
    </div>

    <AppError v-if="error" :error="error" @retry="fetchList" />

    <template v-else>
      <el-table v-loading="loading" :data="list" stripe class="ef-table" empty-text="暂无流程">
        <el-table-column prop="name" label="名称" min-width="180">
          <template #default="{ row }"><span class="ef-name">{{ row.name }}</span></template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="STATUS_MAP[row.status]?.tagType || ''" size="small">{{ STATUS_MAP[row.status]?.label || row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="更新时间" width="150">
          <template #default="{ row }">{{ formatDateTime(row.updated_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click.stop="openDesign(row)">设计</el-button>
            <el-button link type="primary" size="small" @click.stop="openEdit(row)" v-if="hasPermission(PERMISSIONS.ETL_EDIT)">编辑</el-button>
            <el-button link type="danger" size="small" @click.stop="handleDelete(row)" v-if="hasPermission(PERMISSIONS.ETL_DELETE)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <AppPagination v-model:page="pagination.page" v-model:page-size="pagination.pageSize" :total="total" @change="fetchList" />
    </template>

    <ETLFlowFormDialog v-model="dialogVisible" :mode="dialogMode" :initial-data="selectedRow" @submit="onFormSubmit" />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import { etlService } from '@/services'
import { debounce } from '@/utils'
import { formatDateTime } from '@/utils/format'
import { STATUS_MAP, STATUS_OPTIONS } from '@/constants/etl'
import { PERMISSIONS } from '@/constants/permissions'
import { useAuthStore } from '@/stores/auth'
import { useListPage } from '@/composables/useListPage'
import { AppError, AppPagination } from '@/components/common'
import ETLFlowFormDialog from '@/components/etl/ETLFlowFormDialog.vue'

const router = useRouter()
const auth = useAuthStore()
const { hasPermission } = auth

const page = useListPage({
  fetchApi: etlService.list,
  defaultFilters: { search: '', status: '' },
  mapParams: ({ filters, pagination }) => ({ page: pagination.page, page_size: pagination.pageSize, ...filters }),
  mapResponse: (res) => ({ items: res.items, total: res.total }),
})
const { list, total, loading, error, filters, pagination, fetchList, resetFilters, onPageChange } = page

const dialogVisible = ref(false)
const dialogMode = ref('create')
const selectedRow = ref(null)

const onSearchInput = debounce(() => { pagination.page = 1; fetchList() }, 300)
function onFilterChange() { pagination.page = 1; fetchList() }
function handleReset() { resetFilters() }

function openCreate() { dialogMode.value = 'create'; selectedRow.value = null; dialogVisible.value = true }
function openEdit(row) { dialogMode.value = 'edit'; selectedRow.value = { ...row }; dialogVisible.value = true }
function openDesign(row) { router.push(`/etl-flows/${row.id}/design`) }

async function onFormSubmit(formData) {
  if (dialogMode.value === 'create') {
    await etlService.create(formData); ElMessage.success('创建成功')
  } else {
    await etlService.update(selectedRow.value.id, formData); ElMessage.success('修改成功')
  }
  fetchList()
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确定删除「${row.name}」吗？`, '删除确认', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' })
    await etlService.delete(row.id); ElMessage.success('删除成功'); fetchList()
  } catch (e) { if (e !== 'cancel') { /* handled */ } }
}

onMounted(() => fetchList())
</script>

<style scoped>
.ef-list { display: flex; flex-direction: column; gap: 16px; }
.search-bar { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
.search-input { width: 280px; flex-shrink: 0; }
.filter-select { width: 130px; flex-shrink: 0; }
.action-bar { display: flex; align-items: center; justify-content: space-between; }
.total-hint { font-size: 13px; color: #9CA3AF; }
.error-card { background: #FFF; border-radius: 12px; padding: 40px; }
.ef-table { border-radius: 8px; overflow: hidden; }
.ef-name { font-weight: 500; color: #1F2937; }
.pagination-wrap { display: flex; justify-content: flex-end; padding-top: 8px; }
</style>
