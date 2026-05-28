<template>
  <div class="page-container">
    <div class="page-header">
      <h1>部门项目隔离策略</h1>
      <p>按部门、项目、数据域配置隔离边界与访问策略</p>
    </div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">筛选</span>
      </template>
      <div class="filter-row">
        <el-input
          v-model="filters.department"
          placeholder="部门名称"
          clearable
          class="filter-input"
          @clear="handleFilter"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select
          v-model="filters.project"
          placeholder="项目"
          clearable
          class="filter-select"
          @change="handleFilter"
        >
          <el-option v-for="item in projectOptions" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
        <el-select
          v-model="filters.status"
          placeholder="状态"
          clearable
          class="filter-select"
          @change="handleFilter"
        >
          <el-option label="已启用" value="enabled" />
          <el-option label="已停用" value="disabled" />
        </el-select>
        <el-button @click="handleReset">重置</el-button>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">隔离策略列表 ({{ filteredList.length }})</span>
          <el-button type="primary" size="small" :icon="Plus" @click="handleCreate">新增策略</el-button>
        </div>
      </template>
      <el-table
        :data="paginatedList"
        stripe
        size="small"
        style="width: 100%"
        empty-text="暂无隔离策略"
      >
        <el-table-column prop="department" label="部门" min-width="100" />
        <el-table-column prop="project" label="项目" min-width="120" />
        <el-table-column prop="dataDomain" label="数据域" min-width="120" />
        <el-table-column label="隔离级别" width="100">
          <template #default="{ row }">
            <el-tag :type="row.levelTag" size="small">{{ row.level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="owner" label="负责人" width="100" />
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 'enabled' ? 'success' : 'info'" size="small">
              {{ row.status === 'enabled' ? '已启用' : '已停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="updatedAt" label="更新时间" width="160" />
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="handleEdit(row)">编辑</el-button>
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
import departmentIsolationService from '@/services/departmentIsolation'

const filters = reactive({
  department: '',
  project: '',
  status: '',
})

const projectOptions = [
  { value: 'data-platform', label: '大数据协同平台' },
  { value: 'user-analytics', label: '用户分析系统' },
  { value: 'order-system', label: '订单管理系统' },
  { value: 'iot-collect', label: 'IoT 数据采集' },
]

const currentPage = ref(1)
const pageSize = ref(10)

const PERM_SCOPE_LABELS = {
  read: '查看', write: '编辑', export: '导出', manage: '管理', share: '分享', execute: '运行'
}

const ISOLATION_LEVEL_LABEL = { strict: '严格', normal: '中等', loose: '宽松' }
const ISOLATION_LEVEL_TAG = { strict: 'danger', normal: 'warning', loose: '' }

const mapPolicy = (p) => ({
  id: p.id,
  department: p.department,
  project: p.project,
  dataDomain: p.data_domain,
  level: ISOLATION_LEVEL_LABEL[p.isolation_level] || p.isolation_level,
  levelTag: ISOLATION_LEVEL_TAG[p.isolation_level] || '',
  owner: p.owner,
  status: p.status,
  updatedAt: p.updated_at || '',
})

const loading = ref(false)
const policies = ref([])

const filteredList = computed(() => {
  return policies.value.filter(p => {
    if (filters.department && !p.department.includes(filters.department)) return false
    if (filters.project && p.project !== filters.project) return false
    if (filters.status && p.status !== filters.status) return false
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
    if (filters.department) params.department = filters.department
    if (filters.project) params.project = filters.project
    if (filters.status) params.status = filters.status
    const res = await departmentIsolationService.list(params)
    policies.value = (res.items || []).map(mapPolicy)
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
  filters.department = ''
  filters.project = ''
  filters.status = ''
  currentPage.value = 1
  loadData()
}

const handleCreate = () => {
  ElMessage.info('新增策略 — 待接入表单对话框')
}

const handleEdit = (row) => {
  ElMessage.info(`编辑策略「${row.department} - ${row.project}」— 待接入表单对话框`)
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确认删除「${row.department} - ${row.project}」的隔离策略？`,
      '删除确认',
      { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
    )
    await departmentIsolationService.delete(row.id)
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

.table-footer { display: flex; justify-content: flex-end; padding: 12px 20px; }
</style>
