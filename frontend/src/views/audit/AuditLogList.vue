<template>
  <div class="page-container">
    <div class="page-header">
      <div class="page-header-text">
        <h1>审计日志</h1>
        <p>查看系统操作记录，按模块、操作、状态等维度进行筛选。</p>
      </div>
      <el-button :loading="loading" @click="fetchList">刷新</el-button>
    </div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">筛选</span>
      </template>
      <div class="filter-row">
        <el-select v-model="filters.module" placeholder="模块" clearable size="small" class="filter-sel" @change="onFilter">
          <el-option v-for="o in MODULE_OPTIONS" :key="o.value" :label="o.label" :value="o.value" />
        </el-select>
        <el-select v-model="filters.action" placeholder="操作" clearable size="small" class="filter-sel" @change="onFilter">
          <el-option v-for="o in ACTION_OPTIONS" :key="o.value" :label="o.label" :value="o.value" />
        </el-select>
        <el-select v-model="filters.status" placeholder="状态" clearable size="small" class="filter-sel" @change="onFilter">
          <el-option v-for="o in STATUS_OPTIONS" :key="o.value" :label="o.label" :value="o.value" />
        </el-select>
        <el-select v-model="filters.method" placeholder="方法" clearable size="small" class="filter-sel" @change="onFilter">
          <el-option v-for="o in METHOD_OPTIONS" :key="o.value" :label="o.label" :value="o.value" />
        </el-select>
        <el-input v-model="filters.operator" placeholder="操作者" clearable size="small" class="filter-in" @input="onSearch" />
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="-"
          start-placeholder="开始"
          end-placeholder="结束"
          value-format="YYYY-MM-DD"
          size="small"
          class="filter-date"
          @change="onFilter"
        />
        <el-button size="small" @click="handleReset">重置</el-button>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">日志列表 ({{ total }})</span>
      </template>

      <AppError v-if="error" :error="error" @retry="fetchList" />

      <template v-else>
        <el-table
          v-loading="loading"
          :data="list"
          stripe
          size="small"
          empty-text="暂无审计记录"
          @row-click="openDetail"
        >
          <el-table-column label="时间" width="150">
            <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
          </el-table-column>
          <el-table-column label="模块" width="90">
            <template #default="{ row }">
              <el-tag size="small" type="info">{{ row.module }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="80">
            <template #default="{ row }">
              <el-tag size="small" :type="row.action === 'delete' ? 'danger' : row.action === 'run' ? 'warning' : ''">
                {{ row.action }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="resource_name" label="资源名称" min-width="140" />
          <el-table-column prop="operator" label="操作者" width="90" />
          <el-table-column label="状态" width="70">
            <template #default="{ row }">
              <el-tag size="small" :type="row.status === 'success' ? 'success' : 'danger'">
                {{ row.status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="方法" width="70">
            <template #default="{ row }">{{ row.method }}</template>
          </el-table-column>
          <el-table-column prop="ip" label="IP" width="110" />
        </el-table>

        <AppPagination
          v-model:page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="total"
          @change="fetchList"
        />
      </template>
    </el-card>

    <AuditDetailDrawer v-model="drawerVisible" :data="selectedRow" />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { auditService } from '@/services'
import { debounce } from '@/utils'
import { formatDateTime } from '@/utils/format'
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
const drawerVisible = ref(false)
const selectedRow = ref(null)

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
.page-container {
  padding: 24px;
  min-height: calc(100vh - 56px);
  background: #f5f7fa;
  display: block;
  gap: 0;
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 20px;
}

.page-header-text {
  flex: 1;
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

.filter-row {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

.filter-sel {
  width: 110px;
}

.filter-in {
  width: 130px;
}

.filter-date {
  width: 240px;
}
</style>
