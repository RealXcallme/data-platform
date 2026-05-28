<template>
  <div class="page-container">
    <div class="page-header">
      <h1>Cron 定时任务</h1>
      <p>创建调度任务并管理启用/停用、立即触发、查看执行记录。</p>
    </div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <h2 class="section-title">新建任务</h2>
      </template>
      <el-form :model="form" label-width="auto" label-position="top" class="form-grid">
        <el-form-item label="名称" class="required-label">
          <el-input v-model="form.name" placeholder="例：每日用户活跃度统计" />
        </el-form-item>
        <el-form-item label="Cron 表达式" class="required-label">
          <el-input v-model="form.cron_expression" placeholder="0 30 2 * * *" />
          <small class="hint">5 段或 6 段 Cron，例如 <code>0 0 * * *</code> 每天 0 点</small>
        </el-form-item>
        <el-form-item label="任务类型">
          <el-select v-model="form.task_type" style="width:100%">
            <el-option label="自定义" value="custom" />
            <el-option label="ETL 流程" value="etl_flow" />
            <el-option label="同步任务" value="sync_task" />
            <el-option label="Shell" value="shell" />
            <el-option label="HTTP 回调" value="http" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标引用 (id 或 URL)">
          <el-input v-model="form.target_ref" placeholder="例：42 或 https://..." />
        </el-form-item>
        <el-form-item label="描述" class="full-width">
          <el-input v-model="form.description" />
        </el-form-item>
      </el-form>
      <div class="actions">
        <el-button @click="resetForm">清空</el-button>
        <el-button type="primary" :disabled="creating" @click="createTask">
          {{ creating ? '保存中…' : '保存任务' }}
        </el-button>
      </div>
      <div v-if="createMsg" :class="['msg', createOk ? 'ok' : 'err']">{{ createMsg }}</div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <h2 class="section-title">已配置任务</h2>
          <el-button size="small" @click="loadList">刷新</el-button>
        </div>
      </template>
      <el-table
        v-if="tasks.length || loadingList"
        :data="tasks"
        v-loading="loadingList"
        empty-text="暂无任务"
        :row-class-name="rowClass"
      >
        <el-table-column label="ID" width="60">
          <template #default="{ row }">#{{ row.id }}</template>
        </el-table-column>
        <el-table-column prop="name" label="名称" />
        <el-table-column label="Cron" width="130">
          <template #default="{ row }"><code>{{ row.cron_expression }}</code></template>
        </el-table-column>
        <el-table-column prop="task_type" label="类型" width="100" />
        <el-table-column label="目标" width="100">
          <template #default="{ row }">{{ row.target_ref || '-' }}</template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <span :class="'status-' + row.status">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column label="最近执行" width="170">
          <template #default="{ row }">{{ row.last_run_at || '-' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 'enabled'"
              link size="small"
              @click="toggle(row, false)"
            >停用</el-button>
            <el-button
              v-else
              link size="small"
              @click="toggle(row, true)"
            >启用</el-button>
            <el-button link type="primary" size="small" @click="trigger(row)">立即触发</el-button>
            <el-button link type="primary" size="small" @click="viewExecutions(row)">执行记录</el-button>
            <el-button link type="danger" size="small" @click="del(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div v-else class="empty">暂无任务</div>
    </el-card>

    <el-card v-if="selectedId" shadow="never" class="section-card">
      <template #header>
        <h2 class="section-title">执行记录 — 任务 #{{ selectedId }}</h2>
      </template>
      <el-table
        v-if="executions.length || loadingExec"
        :data="executions"
        v-loading="loadingExec"
        empty-text="暂无执行记录"
      >
        <el-table-column label="ID" width="60">
          <template #default="{ row }">#{{ row.id }}</template>
        </el-table-column>
        <el-table-column prop="trigger" label="触发" width="80" />
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <span :class="'status-' + row.status">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="started_at" label="开始时间" width="170" />
        <el-table-column label="完成时间" width="170">
          <template #default="{ row }">{{ row.finished_at || '-' }}</template>
        </el-table-column>
        <el-table-column label="耗时(ms)" width="90">
          <template #default="{ row }">{{ row.duration_ms ?? '-' }}</template>
        </el-table-column>
        <el-table-column label="输出" min-width="150">
          <template #default="{ row }">
            <small>{{ row.output || row.error || '-' }}</small>
          </template>
        </el-table-column>
      </el-table>
      <div v-else class="empty">暂无执行记录</div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { scheduleService } from '@/services/schedule'

const tasks = ref([])
const loadingList = ref(false)
const creating = ref(false)
const createMsg = ref('')
const createOk = ref(false)
const selectedId = ref(null)
const executions = ref([])
const loadingExec = ref(false)
const statusFilter = ref('all')

const form = reactive({
  name: '', cron_expression: '0 0 * * *', task_type: 'custom',
  target_ref: '', description: '',
})

function resetForm() {
  form.name = ''; form.cron_expression = '0 0 * * *'
  form.task_type = 'custom'; form.target_ref = ''; form.description = ''
  createMsg.value = ''
}

async function loadList() {
  loadingList.value = true
  try {
    const params = { page: 1, page_size: 100 }
    if (statusFilter.value !== 'all') params.status = statusFilter.value
    const res = await scheduleService.list(params)
    tasks.value = res?.items || []
  } catch (e) {
    tasks.value = []
    ElMessage.error(e?.message || '加载失败')
  } finally {
    loadingList.value = false
  }
}

function rowClass({ row }) {
  return row.id === selectedId.value ? 'active-row' : ''
}

async function createTask() {
  if (!form.name.trim() || !form.cron_expression.trim()) {
    createOk.value = false; createMsg.value = '名称与 Cron 表达式必填'; return
  }
  creating.value = true; createMsg.value = ''
  try {
    await scheduleService.create({ ...form })
    createOk.value = true; createMsg.value = '已创建'
    resetForm()
    await loadList()
  } catch (e) {
    createOk.value = false
    createMsg.value = e?.message || '创建失败'
  } finally {
    creating.value = false
  }
}

async function toggle(t, enable) {
  try {
    if (enable) {
      await scheduleService.enable(t.id)
      ElMessage.success(`任务「${t.name}」已启用`)
    } else {
      await scheduleService.disable(t.id)
      ElMessage.success(`任务「${t.name}」已停用`)
    }
    await loadList()
  } catch (e) {
    ElMessage.error(e?.message || '操作失败')
  }
}

async function trigger(t) {
  try {
    await scheduleService.trigger(t.id)
    selectedId.value = t.id
    await loadExecutions(t.id)
    await loadList()
    ElMessage.success('任务已触发')
  } catch (e) {
    ElMessage.error(e?.message || '触发失败')
  }
}

async function viewExecutions(t) {
  selectedId.value = t.id
  await loadExecutions(t.id)
}

async function loadExecutions(id) {
  loadingExec.value = true
  try {
    const res = await scheduleService.listExecutions(id, { page: 1, page_size: 30 })
    executions.value = res?.items || []
  } catch (e) {
    executions.value = []
  } finally {
    loadingExec.value = false
  }
}

async function del(t) {
  ElMessageBox.confirm(
    `确认删除任务「${t.name}」？`,
    '删除确认',
    { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
  ).then(async () => {
    try {
      await scheduleService.delete(t.id)
      if (selectedId.value === t.id) { selectedId.value = null; executions.value = [] }
      await loadList()
      ElMessage.success('已删除')
    } catch (e) {
      ElMessage.error(e?.message || '删除失败')
    }
  }).catch(() => {})
}

onMounted(() => { loadList() })
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; display: block; gap: 0; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }

.section-card { margin-bottom: 8px; border: 1px solid #e5e7eb; border-radius: 6px; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__header) { padding: 10px 16px; border-bottom: 1px solid #f3f4f6; }
.section-card :deep(.el-card__body) { padding: 16px; }

.card-title { font-size: 14px; font-weight: 600; color: #1f2937; }

.card-head { display: flex; justify-content: space-between; align-items: center; }

.form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0 16px; }
.form-grid :deep(.el-form-item) { margin-bottom: 12px; }
.form-grid :deep(.el-form-item__label) { font-size: 12px; color: #6b7280; }
.form-grid .full-width { grid-column: 1 / -1; }

.required-label :deep(.el-form-item__label)::after { content: ' *'; color: #DC2626; }

.hint { display: block; font-size: 11px; color: #9ca3af; margin-top: 2px; }
.hint code { background: #f3f4f6; padding: 0 4px; border-radius: 4px; }

.actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 16px; }

.msg { margin-top: 12px; font-size: 13px; padding: 8px 12px; border-radius: 6px; }
.msg.ok { background: #dcfce7; color: #166534; }
.msg.err { background: #fee2e2; color: #b91c1c; }

.empty { color: #9ca3af; font-size: 13px; padding: 16px 0; text-align: center; }

code { background: #f3f4f6; padding: 2px 6px; border-radius: 4px; font-size: 12px; color: #6b7280; }

:deep(.active-row) { background: #eff6ff; }
:deep(.active-row:hover > td) { background: #eff6ff !important; }
</style>
