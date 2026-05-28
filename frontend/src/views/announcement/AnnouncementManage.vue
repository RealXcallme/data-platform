<template>
  <div class="page-container">
    <div class="page-header">
      <h1>公告管理</h1>
      <p>发布与管理系统公告，查看阅读和回执统计</p>
    </div>

    <el-card shadow="never" class="section-card">
      <div class="toolbar">
        <div class="toolbar-left">
          <el-input v-model="searchKeyword" placeholder="搜索标题或内容" clearable style="width: 240px" @clear="fetchList" @keyup.enter="fetchList">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 120px" @change="fetchList">
            <el-option label="已发布" value="active" />
            <el-option label="已归档" value="archived" />
          </el-select>
          <el-select v-model="filterPriority" placeholder="优先级" clearable style="width: 120px" @change="fetchList">
            <el-option label="紧急" value="critical" />
            <el-option label="高" value="high" />
            <el-option label="普通" value="standard" />
            <el-option label="低" value="low" />
          </el-select>
          <el-button @click="fetchList">搜索</el-button>
        </div>
        <div class="toolbar-right">
          <el-button type="primary" @click="openCreate"><el-icon><Plus /></el-icon>发布公告</el-button>
        </div>
      </div>

      <el-table :data="tableData" v-loading="loading" stripe border style="width: 100%">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="title" label="标题" min-width="180" show-overflow-tooltip />
        <el-table-column prop="priority" label="优先级" width="90">
          <template #default="{ row }">
            <el-tag :type="priorityTag(row.priority)" size="small">{{ priorityLabel(row.priority) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">{{ row.status === 'active' ? '已发布' : '已归档' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="目标部门" width="120" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.target_departments && row.target_departments.length">{{ row.target_departments.join(', ') }}</span>
            <el-tag v-else size="small" type="info">全员</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建人" width="100">
          <template #default="{ row }">{{ row.created_by?.username || '-' }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column prop="expires_at" label="过期时间" width="170">
          <template #default="{ row }">{{ row.expires_at ? formatTime(row.expires_at) : '-' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button v-if="row.status === 'active'" link type="primary" size="small" @click="openEdit(row)">编辑</el-button>
            <el-button link size="small" @click="openStats(row)">统计</el-button>
            <el-button v-if="row.status === 'active'" link type="warning" size="small" @click="handleArchive(row)">归档</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="page" :page-size="pageSize" :total="total"
          layout="total, prev, pager, next" @current-change="fetchList"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogMode === 'create' ? '发布公告' : '编辑公告'" width="600px" @closed="resetForm">
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="80px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="公告标题" maxlength="200" show-word-limit />
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input v-model="form.content" type="textarea" :rows="6" placeholder="公告内容" maxlength="5000" show-word-limit />
        </el-form-item>
        <el-form-item label="优先级" prop="priority">
          <el-select v-model="form.priority" style="width: 100%">
            <el-option label="紧急" value="critical" />
            <el-option label="高" value="high" />
            <el-option label="普通" value="standard" />
            <el-option label="低" value="low" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标部门" prop="target_departments">
          <el-select v-model="form.target_departments" multiple filterable allow-create placeholder="选择或输入部门（留空=全员）" style="width: 100%">
            <el-option v-for="d in deptOptions" :key="d" :label="d" :value="d" />
          </el-select>
        </el-form-item>
        <el-form-item label="过期时间" prop="expires_at">
          <el-date-picker v-model="form.expires_at" type="datetime" placeholder="选择过期时间（可选）" style="width: 100%" value-format="YYYY-MM-DDTHH:mm:ss" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">{{ dialogMode === 'create' ? '发布' : '保存' }}</el-button>
      </template>
    </el-dialog>

    <el-drawer v-model="statsVisible" title="阅读与回执统计" size="500px">
      <div v-loading="statsLoading">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="公告">{{ statsData.announcement_title }}</el-descriptions-item>
          <el-descriptions-item label="系统总用户">{{ statsData.total_users }}</el-descriptions-item>
          <el-descriptions-item label="已读用户">{{ statsData.read_count }}</el-descriptions-item>
          <el-descriptions-item label="未读用户">{{ statsData.unread_count }}</el-descriptions-item>
          <el-descriptions-item label="回执用户">{{ statsData.receipt_count }}</el-descriptions-item>
        </el-descriptions>

        <h4 style="margin: 16px 0 8px">已读用户（{{ statsData.read_users?.length || 0 }}）</h4>
        <el-table :data="statsData.read_users || []" size="small" max-height="300">
          <el-table-column prop="username" label="用户名" />
          <el-table-column prop="email" label="邮箱" />
          <el-table-column label="阅读时间">
            <template #default="{ row }">{{ formatTime(row.read_at) }}</template>
          </el-table-column>
        </el-table>

        <h4 style="margin: 16px 0 8px">回执用户（{{ statsData.receipt_users?.length || 0 }}）</h4>
        <el-table :data="statsData.receipt_users || []" size="small" max-height="300">
          <el-table-column prop="username" label="用户名" />
          <el-table-column prop="email" label="邮箱" />
          <el-table-column label="确认时间">
            <template #default="{ row }">{{ formatTime(row.confirmed_at) }}</template>
          </el-table-column>
          <el-table-column prop="notes" label="备注" />
        </el-table>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Plus } from '@element-plus/icons-vue'
import { announcementService } from '@/services'

const loading = ref(false)
const tableData = ref([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchKeyword = ref('')
const filterStatus = ref('')
const filterPriority = ref('')

const deptOptions = ['engineering', 'sales', 'marketing', 'finance', 'hr', 'operations']

const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingId = ref(null)
const submitting = ref(false)
const formRef = ref(null)
const form = reactive({
  title: '',
  content: '',
  priority: 'standard',
  target_departments: [],
  expires_at: null,
})
const formRules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  content: [{ required: true, message: '请输入内容', trigger: 'blur' }],
  priority: [{ required: true, message: '请选择优先级', trigger: 'change' }],
}

const statsVisible = ref(false)
const statsLoading = ref(false)
const statsData = reactive({
  announcement_title: '',
  total_users: 0,
  read_count: 0,
  unread_count: 0,
  receipt_count: 0,
  read_users: [],
  receipt_users: [],
})

function priorityTag(p) {
  const map = { critical: 'danger', high: 'warning', standard: 'info', low: '' }
  return map[p] || 'info'
}

function priorityLabel(p) {
  const map = { critical: '紧急', high: '高', standard: '普通', low: '低' }
  return map[p] || p
}

function formatTime(v) {
  if (!v) return '-'
  return new Date(v).toLocaleString('zh-CN')
}

async function fetchList() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (searchKeyword.value) params.keyword = searchKeyword.value
    if (filterStatus.value) params.status = filterStatus.value
    if (filterPriority.value) params.priority = filterPriority.value
    const res = await announcementService.list(params)
    tableData.value = res.items || []
    total.value = res.total || 0
  } catch (e) {
    tableData.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function openCreate() {
  dialogMode.value = 'create'
  editingId.value = null
  resetForm()
  dialogVisible.value = true
}

function openEdit(row) {
  dialogMode.value = 'edit'
  editingId.value = row.id
  form.title = row.title
  form.content = row.content
  form.priority = row.priority
  form.target_departments = row.target_departments || []
  form.expires_at = row.expires_at || null
  dialogVisible.value = true
}

function resetForm() {
  form.title = ''
  form.content = ''
  form.priority = 'standard'
  form.target_departments = []
  form.expires_at = null
  formRef.value?.resetFields()
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    const data = {
      title: form.title,
      content: form.content,
      priority: form.priority,
      target_departments: form.target_departments.length ? form.target_departments : null,
      expires_at: form.expires_at || null,
    }
    if (dialogMode.value === 'create') {
      await announcementService.create(data)
      ElMessage.success('公告发布成功')
    } else {
      await announcementService.update(editingId.value, data)
      ElMessage.success('公告更新成功')
    }
    dialogVisible.value = false
    fetchList()
  } catch (e) {
    ElMessage.error(e?.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

async function handleArchive(row) {
  try {
    await ElMessageBox.confirm(`确定要归档公告「${row.title}」吗？归档后普通用户将无法查看。`, '确认归档', {
      type: 'warning',
    })
  } catch {
    return
  }
  try {
    await announcementService.archive(row.id)
    ElMessage.success('公告已归档')
    fetchList()
  } catch (e) {
    ElMessage.error(e?.message || '归档失败')
  }
}

async function openStats(row) {
  statsVisible.value = true
  statsLoading.value = true
  try {
    const res = await announcementService.getStats(row.id)
    Object.assign(statsData, res)
  } catch (e) {
    ElMessage.error('获取统计失败')
  } finally {
    statsLoading.value = false
  }
}

onMounted(() => {
  fetchList()
})
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; }
.page-header { margin-bottom: 12px; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }
.section-card { border: 1px solid #e5e7eb; border-radius: 6px; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__body) { padding: 16px; }
.toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; flex-wrap: wrap; gap: 8px; }
.toolbar-left { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.pagination-wrap { display: flex; justify-content: flex-end; margin-top: 12px; }
</style>
