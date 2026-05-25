<template>
  <div class="page-container">
    <AppPageHeader title="团队协同" description="团队工作空间与协作">
      <template #actions>
        <el-button type="primary" @click="openCreate"><el-icon><Plus /></el-icon> 新建空间</el-button>
      </template>
    </AppPageHeader>
    <div class="page-searchbar">
      <el-input v-model="filters.search" placeholder="搜索空间名称" clearable class="search-input" @input="debounced(onSearch)" @clear="onSearch"><template #prefix><el-icon><Search /></el-icon></template></el-input>
      <el-button @click="resetFilters">重置</el-button>
    </div>
    <AppError v-if="error" :error="error" @retry="fetchList" />
    <template v-else>
      <el-table v-loading="loading" :data="list" stripe class="page-table" @row-click="openDetail" empty-text="暂无工作空间">
        <el-table-column prop="name" label="名称" min-width="180"><template #default="{ row }"><span class="ws-name">{{ row.name }}</span></template></el-table-column>
        <el-table-column prop="description" label="描述" min-width="140"><template #default="{ row }">{{ row.description || '-' }}</template></el-table-column>
        <el-table-column label="成员" width="70"><template #default="{ row }">{{ row.member_count || 0 }}</template></el-table-column>
        <el-table-column label="公告" width="70"><template #default="{ row }">{{ row.announcement_count || 0 }}</template></el-table-column>
        <el-table-column label="状态" width="80"><template #default="{ row }"><el-tag size="small" :type="row.status==='active'?'success':''">{{ row.status==='active'?'活跃':'归档' }}</el-tag></template></el-table-column>
        <el-table-column label="创建时间" width="150"><template #default="{ row }">{{ formatDateTime(row.created_at) }}</template></el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click.stop="openDetail(row)">查看</el-button>
            <el-button link type="primary" size="small" @click.stop="openEdit(row)">编辑</el-button>
            <el-button link type="danger" size="small" @click.stop="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <AppPagination v-model:page="pagination.page" v-model:page-size="pagination.pageSize" :total="total" @change="onPageChange" />
    </template>
    <WorkspaceFormDialog v-model="dialogVisible" :mode="dialogMode" :initial-data="selectedRow" @submit="onFormSubmit" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'; import { useRouter } from 'vue-router'; import { ElMessageBox } from 'element-plus'; import { Search, Plus } from '@element-plus/icons-vue'; import { notifySuccess } from '@/utils/notify'
import { workspaceService } from '@/services'; import { debounce } from '@/utils'; import { formatDateTime } from '@/utils/format'
import { AppPageHeader, AppError, AppPagination } from '@/components/common'
import { useListPage } from '@/composables/useListPage'
import WorkspaceFormDialog from '@/components/collaboration/WorkspaceFormDialog.vue'

const router = useRouter()

const page = useListPage({
  fetchApi: workspaceService.list,
  defaultFilters: { search: '' },
  mapParams: ({ filters, pagination }) => ({ page: pagination.page, page_size: pagination.pageSize, search: filters.search }),
  mapResponse: (res) => ({ items: res.items, total: res.total }),
})

const { list, total, loading, error, filters, pagination, fetchList, resetFilters, onPageChange, onSearch } = page
const debounced = debounce(onSearch, 300)

const dialogVisible = ref(false); const dialogMode = ref('create'); const selectedRow = ref(null)

function openCreate() { dialogMode.value = 'create'; selectedRow.value = null; dialogVisible.value = true }
function openEdit(row) { dialogMode.value = 'edit'; selectedRow.value = { ...row }; dialogVisible.value = true }
function openDetail(row) { router.push(`/workspaces/${row.id}`) }
async function onFormSubmit(data) { if (dialogMode.value === 'create') { await workspaceService.create(data); notifySuccess('创建成功') } else { await workspaceService.update(selectedRow.value.id, data); notifySuccess('修改成功') }; fetchList() }
async function handleDelete(row) { try { await ElMessageBox.confirm(`确定删除「${row.name}」？`, '删除确认', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }); await workspaceService.delete(row.id); notifySuccess('删除成功'); fetchList() } catch (e) { if (e !== 'cancel') {} } }
onMounted(() => fetchList())
</script>
<style scoped>
.search-input{width:280px}
.ws-name{font-weight:500;color:#1F2937}
</style>
