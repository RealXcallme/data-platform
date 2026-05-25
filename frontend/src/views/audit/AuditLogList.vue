<template>
  <div class="page-container">
    <div class="al-filters">
      <el-select v-model="filters.module" placeholder="模块" clearable size="small" class="al-sel" @change="onFilter"><el-option v-for="o in MODULE_OPTIONS" :key="o.value" :label="o.label" :value="o.value" /></el-select>
      <el-select v-model="filters.action" placeholder="操作" clearable size="small" class="al-sel" @change="onFilter"><el-option v-for="o in ACTION_OPTIONS" :key="o.value" :label="o.label" :value="o.value" /></el-select>
      <el-select v-model="filters.status" placeholder="状态" clearable size="small" class="al-sel" @change="onFilter"><el-option v-for="o in STATUS_OPTIONS" :key="o.value" :label="o.label" :value="o.value" /></el-select>
      <el-select v-model="filters.method" placeholder="方法" clearable size="small" class="al-sel" @change="onFilter"><el-option v-for="o in METHOD_OPTIONS" :key="o.value" :label="o.label" :value="o.value" /></el-select>
      <el-input v-model="filters.operator" placeholder="操作者" clearable size="small" class="al-in" @input="onSearch" />
      <el-date-picker v-model="dateRange" type="daterange" range-separator="-" start-placeholder="开始" end-placeholder="结束" value-format="YYYY-MM-DD" size="small" class="al-date" @change="onFilter" />
      <el-button size="small" @click="handleReset">重置</el-button>
    </div>

    <AppError v-if="error" :error="error" @retry="fetchList" />

    <template v-else>
      <el-table v-loading="loading" :data="list" stripe size="small" class="page-table" @row-click="openDetail" empty-text="暂无审计记录">
        <el-table-column label="时间" width="150"><template #default="{ row }">{{ formatDateTime(row.created_at) }}</template></el-table-column>
        <el-table-column label="模块" width="90"><template #default="{ row }"><el-tag size="small" type="info">{{ row.module }}</el-tag></template></el-table-column>
        <el-table-column label="操作" width="80"><template #default="{ row }"><el-tag size="small" :type="row.action==='delete'?'danger':row.action==='run'?'warning':''">{{ row.action }}</el-tag></template></el-table-column>
        <el-table-column prop="resource_name" label="资源名称" min-width="140" />
        <el-table-column prop="operator" label="操作者" width="90" />
        <el-table-column label="状态" width="70"><template #default="{ row }"><el-tag size="small" :type="row.status==='success'?'success':'danger'">{{ row.status }}</el-tag></template></el-table-column>
        <el-table-column label="方法" width="70"><template #default="{ row }">{{ row.method }}</template></el-table-column>
        <el-table-column prop="ip" label="IP" width="110" />
      </el-table>
      <AppPagination v-model:page="pagination.page" v-model:page-size="pagination.pageSize" :total="total" @change="fetchList" />
    </template>

    <AuditDetailDrawer v-model="drawerVisible" :data="selectedRow" />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'; import { ElMessage } from 'element-plus'
import { auditService } from '@/services'; import { debounce } from '@/utils'; import { formatDateTime } from '@/utils/format'
import { MODULE_OPTIONS, ACTION_OPTIONS, STATUS_OPTIONS, METHOD_OPTIONS } from '@/constants/audit'
import { useListPage } from '@/composables/useListPage'
import { AppError, AppPagination } from '@/components/common'
import AuditDetailDrawer from '@/components/audit/AuditDetailDrawer.vue'

const page = useListPage({
  fetchApi: auditService.list,
  defaultFilters: { module: '', action: '', status: '', method: '', operator: '' },
  mapParams: ({ filters, pagination }) => ({ page: pagination.page, page_size: pagination.pageSize, ...filters }),
  mapResponse: (res) => ({ items: res.items, total: res.total }),
})
const { list, total, loading, error, filters, pagination, fetchList: baseFetch, resetFilters, onPageChange } = page

const dateRange = ref(null)
const drawerVisible = ref(false); const selectedRow = ref(null)

// wrap: inject dateRange into params
async function fetchList() {
  loading.value = true; error.value = null
  try {
    const params = { page: pagination.page, page_size: pagination.pageSize, ...filters }
    if (dateRange.value?.length === 2) { params.start_date = dateRange.value[0]; params.end_date = dateRange.value[1] }
    const res = await auditService.list(params)
    list.value = res.items || []; total.value = res.total || 0
  } catch (e) { error.value = e?.message || '加载失败'; list.value = [] }
  finally { loading.value = false }
}

const onSearch = debounce(() => { pagination.page = 1; fetchList() }, 300)
function onFilter() { pagination.page = 1; fetchList() }
function handleReset() { resetFilters(); dateRange.value = null; fetchList() }
function openDetail(row) { selectedRow.value = { ...row }; drawerVisible.value = true }
onMounted(() => fetchList())
</script>
<style scoped>
.al-filters{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.al-sel{width:110px}.al-in{width:130px}.al-date{width:240px}
</style>
