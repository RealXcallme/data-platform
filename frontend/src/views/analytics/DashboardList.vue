<template>
  <div class="page-container">
    <AppPageHeader title="分析看板" description="创建和管理数据分析看板">
      <template #actions>
        <el-button type="primary" @click="openCreate"><el-icon><Plus /></el-icon> 新建看板</el-button>
      </template>
    </AppPageHeader>
    <div class="page-searchbar">
      <el-input v-model="filters.search" placeholder="搜索看板名称" clearable class="search-input" @input="debounced(onSearch)" @clear="onSearch"><template #prefix><el-icon><Search /></el-icon></template></el-input>
      <el-button @click="resetFilters">重置</el-button>
    </div>
    <AppError v-if="error" :error="error" @retry="fetchList" />
    <template v-else>
      <el-table v-loading="loading" :data="list" stripe class="page-table" @row-click="openDetail" empty-text="暂无看板">
        <el-table-column prop="name" label="名称" min-width="200"><template #default="{ row }"><span class="db-name">{{ row.name }}</span></template></el-table-column>
        <el-table-column label="图表数" width="100"><template #default="{ row }">{{ row.widget_count || 0 }}</template></el-table-column>
        <el-table-column label="状态" width="90"><template #default="{ row }"><el-tag :type="STATUS_MAP[row.status]?.tagType || ''" size="small">{{ STATUS_MAP[row.status]?.label || row.status }}</el-tag></template></el-table-column>
        <el-table-column label="更新时间" width="150"><template #default="{ row }">{{ formatDateTime(row.updated_at) }}</template></el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click.stop="openEdit(row)">编辑</el-button>
            <el-button link type="danger" size="small" @click.stop="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <AppPagination v-model:page="pagination.page" v-model:page-size="pagination.pageSize" :total="total" @change="onPageChange" />
    </template>
    <DashboardFormDialog v-model="dialogVisible" :mode="dialogMode" :initial-data="selectedRow" @submit="onFormSubmit" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { notifySuccess } from '@/utils/notify'
import { Search, Plus } from '@element-plus/icons-vue'
import { analyticsService } from '@/services'
import { debounce } from '@/utils'
import { formatDateTime } from '@/utils/format'
import { STATUS_MAP } from '@/constants/analytics'
import { AppPageHeader, AppError, AppPagination } from '@/components/common'
import { useListPage } from '@/composables/useListPage'
import DashboardFormDialog from '@/components/analytics/DashboardFormDialog.vue'

const router = useRouter()

const page = useListPage({
  fetchApi: analyticsService.listDashboards,
  defaultFilters: { search: '' },
  mapParams: ({ filters, pagination }) => ({ page: pagination.page, page_size: pagination.pageSize, search: filters.search }),
  mapResponse: (res) => ({ items: res.items, total: res.total }),
})

const { list, total, loading, error, filters, pagination, fetchList, resetFilters, onPageChange, onSearch } = page
const debounced = debounce(onSearch, 300)

const dialogVisible = ref(false); const dialogMode = ref('create'); const selectedRow = ref(null)

function openCreate() { dialogMode.value = 'create'; selectedRow.value = null; dialogVisible.value = true }
function openEdit(row) { dialogMode.value = 'edit'; selectedRow.value = { ...row }; dialogVisible.value = true }
function openDetail(row) { router.push(`/dashboards/${row.id}`) }
async function onFormSubmit(data) { if (dialogMode.value === 'create') { await analyticsService.createDashboard(data); notifySuccess('创建成功') } else { await analyticsService.updateDashboard(selectedRow.value.id, data); notifySuccess('修改成功') }; fetchList() }
async function handleDelete(row) { try { await ElMessageBox.confirm(`确定删除「${row.name}」？`, '删除确认', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }); await analyticsService.deleteDashboard(row.id); notifySuccess('删除成功'); fetchList() } catch (e) { if (e !== 'cancel') {} } }
onMounted(() => fetchList())
</script>
<style scoped>
.search-input{width:280px}
.db-name{font-weight:500;color:#1F2937}
</style>
