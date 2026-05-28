<template>
  <div class="page-container">
    <div class="page-header">
      <h1>资源级访问控制</h1>
      <p>管理数据表、字段、报表、任务等资源的细粒度授权</p>
    </div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">筛选</span>
      </template>
      <div class="filter-row">
        <el-select
          v-model="filters.resourceType"
          placeholder="资源类型"
          clearable
          class="filter-select"
          @change="handleFilter"
        >
          <el-option label="数据表" value="table" />
          <el-option label="字段" value="column" />
          <el-option label="报表" value="report" />
          <el-option label="任务" value="task" />
          <el-option label="看板" value="dashboard" />
        </el-select>
        <el-input
          v-model="filters.grantee"
          placeholder="授权对象"
          clearable
          class="filter-input"
          @clear="handleFilter"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select
          v-model="filters.effectiveStatus"
          placeholder="生效状态"
          clearable
          class="filter-select"
          @change="handleFilter"
        >
          <el-option label="已生效" value="active" />
          <el-option label="待生效" value="pending" />
          <el-option label="已过期" value="expired" />
        </el-select>
        <el-button @click="handleReset">重置</el-button>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">授权规则列表 ({{ filteredList.length }})</span>
          <el-button type="primary" size="small" :icon="Plus" @click="handleCreate">新增授权</el-button>
        </div>
      </template>
      <el-table
        :data="paginatedList"
        stripe
        size="small"
        style="width: 100%"
        empty-text="暂无授权规则"
      >
        <el-table-column prop="resourceName" label="资源名称" min-width="140" show-overflow-tooltip />
        <el-table-column label="资源类型" width="100">
          <template #default="{ row }">
            <el-tag size="small" effect="plain">{{ row.resourceTypeLabel }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="grantee" label="授权对象" min-width="120" />
        <el-table-column label="权限范围" width="160">
          <template #default="{ row }">
            <div class="perm-scope">
              <el-tag v-for="perm in row.permissions" :key="perm" size="small" class="perm-tag">
                {{ perm }}
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="生效状态" width="100">
          <template #default="{ row }">
            <el-tag
              :type="row.effectiveStatus === 'active' ? 'success' : row.effectiveStatus === 'pending' ? 'warning' : 'info'"
              size="small"
            >
              {{ row.effectiveStatus === 'active' ? '已生效' : row.effectiveStatus === 'pending' ? '待生效' : '已过期' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="expireTime" label="过期时间" width="160" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button link type="primary" size="small" @click="handleRevoke(row)">撤销</el-button>
            <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="table-footer" v-if="filteredList.length > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="filteredList.length"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          background
          small
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import resourceAccessService from '@/services/resourceAccess'

const resourceTypeLabels = {
  table: '数据表',
  column: '字段',
  report: '报表',
  task: '任务',
  dashboard: '看板',
}

const PERM_SCOPE_LABELS = {
  read: '查看', write: '编辑', export: '导出', manage: '管理', share: '分享', execute: '运行'
}

const mapRule = (r) => ({
  id: r.id,
  resourceName: r.resource_name,
  resourceType: r.resource_type,
  resourceTypeLabel: resourceTypeLabels[r.resource_type] || r.resource_type,
  grantee: r.subject_name,
  permissions: (r.permission_scope || []).map(p => PERM_SCOPE_LABELS[p] || p),
  effectiveStatus: r.status,
  expireTime: r.expired_at || '永久',
})

const filters = reactive({
  resourceType: '',
  grantee: '',
  effectiveStatus: '',
})

const currentPage = ref(1)
const pageSize = ref(10)

const loading = ref(false)
const rules = ref([])

const filteredList = computed(() => {
  return rules.value.filter(r => {
    if (filters.resourceType && r.resourceType !== filters.resourceType) return false
    if (filters.grantee && !r.grantee.includes(filters.grantee)) return false
    if (filters.effectiveStatus && r.effectiveStatus !== filters.effectiveStatus) return false
    return true
  })
})

const paginatedList = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return filteredList.value.slice(start, start + pageSize.value)
})

const loadData = async () => {
  loading.value = true
  try {
    const params = { page: 1, page_size: 100 }
    if (filters.resourceType) params.resource_type = filters.resourceType
    if (filters.grantee) params.subject_name = filters.grantee
    if (filters.effectiveStatus) params.status = filters.effectiveStatus
    const res = await resourceAccessService.list(params)
    rules.value = (res.items || []).map(mapRule)
  } catch (e) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const handleFilter = () => {
  currentPage.value = 1
  loadData()
}

const handleReset = () => {
  filters.resourceType = ''
  filters.grantee = ''
  filters.effectiveStatus = ''
  currentPage.value = 1
  loadData()
}

const handleCreate = () => {
  ElMessage.info('新增授权 — 待接入表单对话框')
}

const handleEdit = (row) => {
  ElMessage.info(`编辑授权「${row.resourceName}」— 待接入表单对话框`)
}

const handleRevoke = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确认撤销「${row.grantee}」对「${row.resourceName}」的授权？`,
      '撤销确认',
      { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
    )
    await resourceAccessService.patch(row.id, { status: 'expired' })
    ElMessage.success('授权已撤销')
    await loadData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message || '操作失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确认删除「${row.grantee}」对「${row.resourceName}」的授权规则？`,
      '删除确认',
      { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
    )
    await resourceAccessService.delete(row.id)
    ElMessage.success('已删除')
    await loadData()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message || '删除失败')
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; display: block; gap: 0; }
.page-header { margin-bottom: 12px; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }

.section-card { margin-bottom: 8px; border: 1px solid #e5e7eb; border-radius: 6px; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__header) { padding: 10px 16px; border-bottom: 1px solid #f3f4f6; }
.section-card :deep(.el-card__body) { padding: 16px; }

.card-title { font-size: 14px; font-weight: 600; color: #1f2937; }
.card-head { display: flex; align-items: center; justify-content: space-between; }

.filter-row { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
.filter-input { width: 220px; flex-shrink: 0; }
.filter-select { width: 160px; flex-shrink: 0; }

.perm-scope { display: flex; gap: 4px; flex-wrap: wrap; }
.perm-tag { margin: 0; }

.table-footer { display: flex; justify-content: flex-end; padding: 12px 20px; }
</style>
