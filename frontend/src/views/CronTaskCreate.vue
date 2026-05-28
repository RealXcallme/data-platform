<template>
  <div class="page-container">
    <div class="page-header">
      <h1>Cron 定时任务</h1>
      <p>创建调度任务并管理启用/停用、立即触发、查看执行记录。</p>
    </div>

    <section class="section-card">
      <h2>新建任务</h2>
      <div class="form-grid">
        <div class="form-group">
          <label class="required">任务名称</label>
          <input v-model="form.name" class="form-input" placeholder="例：每日用户活跃度统计" />
        </div>
        <div class="form-group">
          <label class="required">Cron 表达式</label>
          <input v-model="form.cron_expression" class="form-input" placeholder="0 30 2 * * *" />
          <small class="hint">5 段或 6 段 Cron，例如 <code>0 0 * * *</code> 每天 0 点</small>
        </div>
        <div class="form-group">
          <label>任务类型</label>
          <select v-model="form.task_type" class="form-select">
            <option value="custom">自定义</option>
            <option value="etl_flow">ETL 流程</option>
            <option value="sync_task">同步任务</option>
            <option value="shell">Shell</option>
            <option value="http">HTTP 回调</option>
          </select>
        </div>
        <div class="form-group">
          <label>目标引用 (id 或 URL)</label>
          <input v-model="form.target_ref" class="form-input" placeholder="例：42 或 https://..." />
        </div>
        <div class="form-group full">
          <label>描述</label>
          <input v-model="form.description" class="form-input" />
        </div>
      </div>
      <div class="actions">
        <button class="btn btn-secondary" @click="resetForm">清空</button>
        <button class="btn btn-primary" :disabled="creating" @click="createTask">
          {{ creating ? '保存中…' : '保存任务' }}
        </button>
      </div>
      <div v-if="createMsg" :class="['msg', createOk ? 'ok' : 'err']">{{ createMsg }}</div>
    </section>

    <section class="section-card">
      <div class="card-head">
        <h2>已配置任务</h2>
        <button class="btn btn-secondary" @click="loadList">刷新</button>
      </div>
      <div v-if="!tasks.length && !loadingList" class="empty">暂无任务</div>
      <table v-else class="tbl">
        <thead>
          <tr><th>ID</th><th>名称</th><th>Cron</th><th>类型</th><th>目标</th><th>状态</th><th>最近执行</th><th>操作</th></tr>
        </thead>
        <tbody>
          <tr v-for="t in tasks" :key="t.id" :class="{ active: selectedId === t.id }" class="task-row" @click="openDetail(t)">
            <td>#{{ t.id }}</td>
            <td>{{ t.name }}</td>
            <td><code>{{ t.cron_expression }}</code></td>
            <td>{{ t.task_type }}</td>
            <td>{{ t.target_ref || '-' }}</td>
            <td :class="t.status">{{ t.status }}</td>
            <td>{{ t.last_run_at || '-' }}</td>
            <td class="op">
              <button v-if="t.status==='enabled'" class="btn-link" @click.stop="toggle(t, false)">停用</button>
              <button v-else class="btn-link" @click.stop="toggle(t, true)">启用</button>
              <button class="btn-link" @click.stop="trigger(t)">立即触发</button>
              <button class="btn-link" @click.stop="viewExecutions(t)">执行记录</button>
              <button class="btn-link danger" @click.stop="del(t)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
    </section>

    <section v-if="selectedId" class="section-card">
      <h2>执行记录 — 任务 #{{ selectedId }}</h2>
      <div v-if="!executions.length && !loadingExec" class="empty">暂无执行记录</div>
      <table v-else class="tbl">
        <thead><tr><th>ID</th><th>触发</th><th>状态</th><th>开始时间</th><th>完成时间</th><th>耗时(ms)</th><th>输出</th></tr></thead>
        <tbody>
          <tr v-for="e in executions" :key="e.id">
            <td>#{{ e.id }}</td><td>{{ e.trigger }}</td>
            <td :class="e.status">{{ e.status }}</td>
            <td>{{ e.started_at }}</td><td>{{ e.finished_at || '-' }}</td>
            <td>{{ e.duration_ms ?? '-' }}</td>
            <td><small>{{ e.output || e.error || '-' }}</small></td>
          </tr>
        </tbody>
      </table>
    </section>

    <el-drawer
      v-model="drawerVisible"
      :title="drawerTitle"
      size="520px"
      :close-on-click-modal="true"
      @close="onDrawerClose"
    >
      <template v-if="detailLoading">
        <div class="drawer-loading">
          <el-icon class="is-loading" :size="24"><Loading /></el-icon>
          <span>加载任务详情…</span>
        </div>
      </template>

      <template v-else-if="detailError">
        <el-result icon="error" title="加载失败" :sub-title="detailError">
          <template #extra>
            <el-button type="primary" @click="fetchDetail(selectedTask?.id)">重试</el-button>
          </template>
        </el-result>
      </template>

      <template v-else-if="taskDetail && !isEditing">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="任务 ID">#{{ taskDetail.id }}</el-descriptions-item>
          <el-descriptions-item label="任务名称">{{ taskDetail.name }}</el-descriptions-item>
          <el-descriptions-item label="Cron 表达式">
            <code>{{ taskDetail.cron_expression }}</code>
          </el-descriptions-item>
          <el-descriptions-item label="任务类型">{{ taskDetail.task_type }}</el-descriptions-item>
          <el-descriptions-item label="目标引用">{{ taskDetail.target_ref || '-' }}</el-descriptions-item>
          <el-descriptions-item label="描述">{{ taskDetail.description || '-' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="taskDetail.status === 'enabled' ? 'success' : 'danger'" size="small">
              {{ taskDetail.status === 'enabled' ? '已启用' : '已停用' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="最近执行">{{ taskDetail.last_run_at || '-' }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ taskDetail.created_at || '-' }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ taskDetail.updated_at || '-' }}</el-descriptions-item>
        </el-descriptions>

        <div class="drawer-history-section">
          <h4 class="drawer-section-title">
            执行历史 (最近 10 条)
            <el-button link type="primary" size="small" @click="fetchExecutionsForDetail">刷新</el-button>
          </h4>
          <el-table v-if="detailExecutions.length" :data="detailExecutions" size="small" class="drawer-exec-table">
            <el-table-column label="ID" width="60">
              <template #default="{ row }">#{{ row.id }}</template>
            </el-table-column>
            <el-table-column label="触发" width="80">
              <template #default="{ row }">{{ row.trigger }}</template>
            </el-table-column>
            <el-table-column label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="execTagType(row.status)" size="small">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="开始时间" width="140">
              <template #default="{ row }">{{ row.started_at }}</template>
            </el-table-column>
            <el-table-column label="耗时(ms)" width="80">
              <template #default="{ row }">{{ row.duration_ms ?? '-' }}</template>
            </el-table-column>
            <el-table-column label="输出" min-width="120">
              <template #default="{ row }">{{ row.output || row.error || '-' }}</template>
            </el-table-column>
          </el-table>
          <el-empty v-else description="暂无执行记录" :image-size="60" />
        </div>

        <div class="drawer-actions">
          <el-button
            :type="taskDetail.status === 'enabled' ? 'warning' : 'success'"
            @click="handleDrawerToggle"
          >
            {{ taskDetail.status === 'enabled' ? '停用' : '启用' }}
          </el-button>
          <el-button type="primary" @click="handleDrawerTrigger">立即触发</el-button>
          <el-button @click="startEdit">编辑</el-button>
          <el-button type="danger" @click="handleDrawerDelete">删除</el-button>
        </div>
      </template>

      <template v-else-if="taskDetail && isEditing">
        <el-form ref="editFormRef" :model="editForm" :rules="editRules" label-width="90px" label-position="top">
          <el-form-item label="任务名称" prop="name">
            <el-input v-model="editForm.name" placeholder="请输入任务名称" />
          </el-form-item>
          <el-form-item label="Cron 表达式" prop="cron_expression">
            <el-input v-model="editForm.cron_expression" placeholder="例：0 30 2 * * *" />
            <small class="drawer-hint">5 段或 6 段 Cron，例如 <code>0 0 * * *</code> 每天 0 点</small>
          </el-form-item>
          <el-form-item label="任务类型">
            <el-select v-model="editForm.task_type" style="width:100%">
              <el-option label="自定义" value="custom" />
              <el-option label="ETL 流程" value="etl_flow" />
              <el-option label="同步任务" value="sync_task" />
              <el-option label="Shell" value="shell" />
              <el-option label="HTTP 回调" value="http" />
            </el-select>
          </el-form-item>
          <el-form-item label="目标引用">
            <el-input v-model="editForm.target_ref" placeholder="例：42 或 https://..." />
          </el-form-item>
          <el-form-item label="描述">
            <el-input v-model="editForm.description" type="textarea" :rows="3" />
          </el-form-item>
          <el-form-item label="状态">
            <el-switch
              v-model="editForm.enabled"
              active-text="启用"
              inactive-text="停用"
              :active-value="true"
              :inactive-value="false"
            />
          </el-form-item>
        </el-form>

        <div class="drawer-actions">
          <el-button @click="cancelEdit">取消</el-button>
          <el-button type="primary" :loading="savingEdit" @click="saveEdit">保存修改</el-button>
        </div>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'
import { scheduleService } from '@/services'

const tasks = ref([])
const executions = ref([])
const selectedId = ref(null)
const loadingList = ref(false)
const loadingExec = ref(false)
const creating = ref(false)
const createMsg = ref('')
const createOk = ref(false)

const form = reactive({
  name: '', cron_expression: '0 0 * * *', task_type: 'custom',
  target_ref: '', description: '',
})

const drawerVisible = ref(false)
const taskDetail = ref(null)
const selectedTask = ref(null)
const detailLoading = ref(false)
const detailError = ref('')
const isEditing = ref(false)
const savingEdit = ref(false)
const detailExecutions = ref([])
const editFormRef = ref(null)

const drawerTitle = computed(() => {
  if (!taskDetail.value) return '任务详情'
  return isEditing.value ? `编辑任务 — #${taskDetail.value.id}` : `任务详情 — #${taskDetail.value.id}`
})

const editForm = reactive({
  name: '',
  cron_expression: '',
  task_type: 'custom',
  target_ref: '',
  description: '',
  enabled: false,
})

const cronValidator = (_rule, value, callback) => {
  if (!value || !value.trim()) {
    callback(new Error('Cron 表达式不能为空'))
    return
  }
  const expr = value.trim()
  const segments = expr.split(/\s+/)
  if (segments.length !== 5 && segments.length !== 6) {
    callback(new Error('Cron 表达式必须为 5 段或 6 段，以空格分隔'))
    return
  }
  const fieldRegex = /^(\*|\d+(-\d+)?(\/\d+)?|\d+(,\d+(-\d+)?)*|\*\/\d+|\?)$/
  for (let i = 0; i < segments.length; i++) {
    if (!fieldRegex.test(segments[i])) {
      callback(new Error(`第 ${i + 1} 段「${segments[i]}」格式不合法`))
      return
    }
  }
  const allowedRanges = [
    [0, 59], [0, 23], [1, 31], [1, 12], [0, 7],
  ]
  for (let i = 0; i < Math.min(segments.length, 5); i++) {
    const seg = segments[i]
    if (seg === '*' || seg === '?' || seg.includes(',')) continue
    const numPart = parseInt(seg.replace(/\/.+$/, '').split('-')[0], 10)
    if (isNaN(numPart)) continue
    const [min, max] = allowedRanges[i]
    if (numPart < min || numPart > max) {
      callback(new Error(`第 ${i + 1} 段值应介于 ${min}-${max}`))
      return
    }
  }
  callback()
}

const editRules = {
  name: [
    { required: true, message: '请输入任务名称', trigger: 'blur' },
  ],
  cron_expression: [
    { required: true, message: '请输入 Cron 表达式', trigger: 'blur' },
    { validator: cronValidator, trigger: 'blur' },
  ],
}

function resetForm() {
  form.name = ''; form.cron_expression = '0 0 * * *'
  form.task_type = 'custom'; form.target_ref = ''; form.description = ''
  createMsg.value = ''
}

async function loadList() {
  loadingList.value = true
  try {
    const res = await scheduleService.list({ page: 1, page_size: 50 })
    tasks.value = res?.items || []
  } catch (e) { tasks.value = [] } finally { loadingList.value = false }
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
    const detail = e?.response?.data?.errors || e?.errors
    createMsg.value = detail ? `参数错误：${JSON.stringify(detail)}` : (e?.message || '创建失败')
  } finally { creating.value = false }
}

async function toggle(t, enable) {
  try {
    if (enable) await scheduleService.enable(t.id)
    else        await scheduleService.disable(t.id)
    await loadList()
    if (drawerVisible.value && taskDetail.value?.id === t.id) {
      await fetchDetail(t.id)
    }
  } catch (e) { ElMessage.error(e?.message || '操作失败') }
}

async function trigger(t) {
  try {
    await scheduleService.trigger(t.id)
    selectedId.value = t.id
    await loadExecutions(t.id)
    await loadList()
    if (drawerVisible.value && taskDetail.value?.id === t.id) {
      await fetchDetail(t.id)
      await fetchExecutionsForDetail()
    }
  } catch (e) { ElMessage.error(e?.message || '触发失败') }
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
  } catch (e) { executions.value = [] } finally { loadingExec.value = false }
}

async function del(t) {
  if (!confirm(`确认删除任务「${t.name}」？`)) return
  try {
    await scheduleService.delete(t.id)
    if (selectedId.value === t.id) { selectedId.value = null; executions.value = [] }
    if (drawerVisible.value && taskDetail.value?.id === t.id) {
      drawerVisible.value = false
      taskDetail.value = null
      selectedTask.value = null
    }
    await loadList()
  } catch (e) { ElMessage.error(e?.message || '删除失败') }
}

async function openDetail(t) {
  selectedTask.value = t
  drawerVisible.value = true
  isEditing.value = false
  await fetchDetail(t.id)
  await fetchExecutionsForDetail()
}

async function fetchDetail(id) {
  if (!id) return
  detailLoading.value = true
  detailError.value = ''
  try {
    const res = await scheduleService.get(id)
    taskDetail.value = res
    if (!isEditing.value) {
      selectedTask.value = res
    }
  } catch (e) {
    detailError.value = e?.message || '加载任务详情失败'
    taskDetail.value = null
  } finally {
    detailLoading.value = false
  }
}

async function fetchExecutionsForDetail() {
  if (!taskDetail.value?.id) { detailExecutions.value = []; return }
  try {
    const res = await scheduleService.listExecutions(taskDetail.value.id, { page: 1, page_size: 10 })
    detailExecutions.value = res?.items || []
  } catch (e) {
    detailExecutions.value = []
  }
}

function execTagType(status) {
  const map = { success: 'success', failed: 'danger', running: 'warning', queued: 'info' }
  return map[status] || 'info'
}

function startEdit() {
  isEditing.value = true
  editForm.name = taskDetail.value.name || ''
  editForm.cron_expression = taskDetail.value.cron_expression || ''
  editForm.task_type = taskDetail.value.task_type || 'custom'
  editForm.target_ref = taskDetail.value.target_ref || ''
  editForm.description = taskDetail.value.description || ''
  editForm.enabled = taskDetail.value.status === 'enabled'
}

function cancelEdit() {
  isEditing.value = false
  editFormRef.value?.resetFields()
}

async function saveEdit() {
  if (!editFormRef.value) return
  try {
    await editFormRef.value.validate()
  } catch {
    ElMessage.warning('请修正表单中的错误')
    return
  }
  savingEdit.value = true
  try {
    const payload = {
      name: editForm.name,
      cron_expression: editForm.cron_expression,
      task_type: editForm.task_type,
      target_ref: editForm.target_ref,
      description: editForm.description,
    }
    await scheduleService.update(taskDetail.value.id, payload)

    if (editForm.enabled !== (taskDetail.value.status === 'enabled')) {
      if (editForm.enabled) {
        await scheduleService.enable(taskDetail.value.id)
      } else {
        await scheduleService.disable(taskDetail.value.id)
      }
    }

    ElMessage.success('任务已更新')
    isEditing.value = false
    await fetchDetail(taskDetail.value.id)
    await fetchExecutionsForDetail()
    await loadList()
    if (selectedId.value === taskDetail.value.id) {
      await loadExecutions(taskDetail.value.id)
    }
  } catch (e) {
    ElMessage.error(e?.message || '更新失败')
  } finally {
    savingEdit.value = false
  }
}

async function handleDrawerToggle() {
  if (!taskDetail.value) return
  const enable = taskDetail.value.status !== 'enabled'
  await toggle(taskDetail.value, enable)
}

async function handleDrawerTrigger() {
  if (!taskDetail.value) return
  await trigger(taskDetail.value)
}

async function handleDrawerDelete() {
  if (!taskDetail.value) return
  await del(taskDetail.value)
}

function onDrawerClose() {
  isEditing.value = false
  detailError.value = ''
}

onMounted(loadList)
</script>

<style scoped>
.page-container { padding:16px; min-height:calc(100vh - 60px); background:#f5f7fa; }
.page-header h1 { font-size:16px; font-weight:600; margin:0 0 4px; color:#1f2937; }
.page-header p  { font-size:12px; color:#6b7280; margin:0 0 16px; }
.section-card { background:#fff; border-radius:6px; padding:16px 20px; margin-bottom:8px; box-shadow:0 1px 2px rgba(0,0,0,.03); }
.section-card h2 { font-size:14px; font-weight:600; margin:0 0 12px; color:#1f2937; }
.card-head { display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; }
.form-grid { display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap:12px; }
.form-group label { display:block; font-size:12px; color:#6b7280; margin-bottom:4px; }
.form-group label.required::after { content:' *'; color:#DC2626; }
.form-group.full { grid-column: 1 / -1; }
.form-input, .form-select { width:100%; padding:6px 10px; border:1px solid #e5e7eb; border-radius:6px; font-size:13px; box-sizing:border-box; }
.hint { display:block; font-size:11px; color:#9ca3af; margin-top:2px; }
.hint code { background:#f3f4f6; padding:0 4px; border-radius:3px; }
.actions { display:flex; gap:8px; justify-content:flex-end; margin-top:12px; }
.btn { padding:6px 14px; border-radius:6px; border:none; cursor:pointer; font-size:13px; }
.btn-primary { background:#2563eb; color:#fff; }
.btn-primary:disabled { opacity:.5; cursor:not-allowed; }
.btn-secondary { background:#f3f4f6; color:#374151; }
.btn-link { background:transparent; border:none; color:#2563eb; cursor:pointer; font-size:12px; margin-right:8px; }
.btn-link.danger { color:#DC2626; }
.msg { margin-top:8px; font-size:13px; padding:6px 10px; border-radius:4px; }
.msg.ok { background:#DCFCE7; color:#166534; }
.msg.err { background:#FEE2E2; color:#B91C1C; }
.empty { color:#9ca3af; font-size:13px; padding:16px 0; text-align:center; }
.tbl { width:100%; border-collapse:collapse; font-size:13px; }
.tbl th, .tbl td { padding:8px 10px; text-align:left; border-bottom:1px solid #f3f4f6; vertical-align:top; }
.tbl tr.active { background:#EFF6FF; }
.tbl th { color:#6b7280; font-weight:500; background:#f9fafb; }
.tbl td.enabled, .tbl td.success { color:#16A34A; }
.tbl td.disabled, .tbl td.failed { color:#DC2626; }
.tbl td.queued, .tbl td.running { color:#0EA5E9; }
.tbl code { background:#f3f4f6; padding:0 4px; border-radius:3px; font-size:12px; }
.tbl .op { white-space:nowrap; }

.task-row { cursor:pointer; }
.task-row:hover { background:#F3F4F6; }

.drawer-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 60px 0;
  color: #9ca3af;
  font-size: 14px;
}

.drawer-history-section {
  margin-top: 24px;
}

.drawer-section-title {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 12px 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.drawer-exec-table {
  border-radius: 6px;
  overflow: hidden;
}

.drawer-actions {
  margin-top: 24px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.drawer-hint {
  display: block;
  font-size: 11px;
  color: #9ca3af;
  margin-top: 2px;
  line-height: 1.5;
}

.drawer-hint code {
  background: #f3f4f6;
  padding: 0 4px;
  border-radius: 3px;
}
</style>
