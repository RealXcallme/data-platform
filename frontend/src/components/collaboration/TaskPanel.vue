<template>
  <div class="tp-root">
    <div class="tp-bar">
      <el-select v-model="filterStatus" placeholder="全部状态" clearable size="small" class="tp-sel" @change="fetch">
        <el-option v-for="s in TASK_STATUS_OPTIONS" :key="s.value" :label="s.label" :value="s.value" />
      </el-select>
      <el-button type="primary" size="small" @click="openCreate" v-if="hasPermission(PERMISSIONS.WORKSPACE_ASSIGN_TASK)">新建任务</el-button>
    </div>
    <el-table :data="tasks" stripe size="small" v-loading="loading" empty-text="暂无任务">
      <el-table-column prop="title" label="标题" min-width="180" />
      <el-table-column prop="assignee" label="负责人" width="90"><template #default="{ row }">{{ row.assignee || '-' }}</template></el-table-column>
      <el-table-column label="状态" width="80"><template #default="{ row }"><el-tag size="small" :type="statusTag(row.status)">{{ statusLabel(row.status) }}</el-tag></template></el-table-column>
      <el-table-column label="优先级" width="70"><template #default="{ row }"><el-tag size="small" :type="row.priority==='high'?'danger':row.priority==='low'?'info':''">{{ row.priority }}</el-tag></template></el-table-column>
      <el-table-column label="截止" width="100"><template #default="{ row }">{{ row.due_date || '-' }}</template></el-table-column>
      <el-table-column label="操作" width="130" v-if="hasPermission(PERMISSIONS.WORKSPACE_ASSIGN_TASK)">
        <template #default="{ row }">
          <el-button link size="small" @click="openEdit(row)">编辑</el-button>
          <el-button link type="danger" size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dlgVisible" :title="dlgMode==='edit'?'编辑任务':'新建任务'" width="500px" @closed="resetForm">
      <el-form :model="form" label-width="70px">
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="负责人"><el-input v-model="form.assignee" /></el-form-item>
        <el-form-item label="状态"><el-select v-model="form.status" class="w-full"><el-option v-for="s in TASK_STATUS_OPTIONS" :key="s.value" :label="s.label" :value="s.value" /></el-select></el-form-item>
        <el-form-item label="优先级"><el-select v-model="form.priority" class="w-full"><el-option v-for="p in TASK_PRIORITY_OPTIONS" :key="p.value" :label="p.label" :value="p.value" /></el-select></el-form-item>
        <el-form-item label="截止日期"><el-date-picker v-model="form.due_date" type="date" value-format="YYYY-MM-DD" class="w-full" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="dlgVisible=false">取消</el-button><el-button type="primary" @click="handleSubmit" :loading="submitting">保存</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'; import { ElMessage, ElMessageBox } from 'element-plus'
import { workspaceService } from '@/services'; import { TASK_STATUS_OPTIONS, TASK_PRIORITY_OPTIONS } from '@/constants/collaboration'
import { PERMISSIONS } from '@/constants/permissions'; import { useAuthStore } from '@/stores/auth'
const props = defineProps({ workspaceId: { type: Number, required: true } })
const auth = useAuthStore(); const { hasPermission } = auth
const tasks = ref([]); const loading = ref(false); const submitting = ref(false); const filterStatus = ref('')
const dlgVisible = ref(false); const dlgMode = ref('create'); const editId = ref(null)
const form = reactive({ title: '', assignee: '', status: 'todo', priority: 'medium', due_date: null, description: '' })

async function fetch() { loading.value = true; try { const params = {}; if (filterStatus.value) params.status = filterStatus.value; const res = await workspaceService.listTasks(props.workspaceId, params); tasks.value = res.items || [] } catch { } finally { loading.value = false } }
function resetForm() { Object.assign(form, { title: '', assignee: '', status: 'todo', priority: 'medium', due_date: null, description: '' }); editId.value = null }
function openCreate() { dlgMode.value = 'create'; dlgVisible.value = true }
function openEdit(t) { dlgMode.value = 'edit'; editId.value = t.id; Object.assign(form, { title: t.title, assignee: t.assignee, status: t.status, priority: t.priority, due_date: t.due_date, description: t.description }); dlgVisible.value = true }
async function handleSubmit() { if (!form.title.trim()) return; submitting.value = true; try { if (dlgMode.value === 'edit') { await workspaceService.updateTask(props.workspaceId, editId.value, { ...form }) } else { await workspaceService.createTask(props.workspaceId, { ...form }) }; ElMessage.success('已保存'); dlgVisible.value = false; fetch() } catch { } finally { submitting.value = false } }
async function handleDelete(t) { try { await ElMessageBox.confirm(`删除「${t.title}」？`, '确认', { type: 'warning' }); await workspaceService.deleteTask(props.workspaceId, t.id); ElMessage.success('已删除'); fetch() } catch (e) { if (e !== 'cancel') {} } }
function statusTag(s) { const m = { todo: 'info', doing: 'warning', done: 'success', blocked: 'danger' }; return m[s] || '' }
function statusLabel(s) { return TASK_STATUS_OPTIONS.find(o => o.value === s)?.label || s }
</script>
<style scoped>.tp-root{display:flex;flex-direction:column;gap:12px}.tp-bar{display:flex;gap:8px;align-items:center}.tp-sel{width:120px}.w-full{width:100%}</style>
