<template>
  <div class="rp-root">
    <div class="rp-bar" v-if="hasPermission(PERMISSIONS.WORKSPACE_SHARE_RESOURCE)">
      <el-button type="primary" size="small" @click="openAdd">共享资源</el-button>
    </div>
    <el-table :data="resources" stripe size="small" v-loading="loading" empty-text="暂无共享资源">
      <el-table-column prop="resource_name" label="资源名称" min-width="180" />
      <el-table-column label="类型" width="100"><template #default="{ row }"><el-tag size="small">{{ typeLabel(row.resource_type) }}</el-tag></template></el-table-column>
      <el-table-column prop="shared_by" label="分享者" width="90" />
      <el-table-column label="时间" width="150"><template #default="{ row }">{{ fmt(row.shared_at) }}</template></el-table-column>
      <el-table-column label="操作" width="70" v-if="hasPermission(PERMISSIONS.WORKSPACE_SHARE_RESOURCE)">
        <template #default="{ row }"><el-button link type="danger" size="small" @click="handleDelete(row)">取消</el-button></template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dlgVisible" title="共享资源" width="440px" @closed="resetForm">
      <el-form :model="form" label-width="80px">
        <el-form-item label="类型"><el-select v-model="form.resource_type" class="w-full"><el-option v-for="r in RESOURCE_TYPE_OPTIONS" :key="r.value" :label="r.label" :value="r.value" /></el-select></el-form-item>
        <el-form-item label="资源ID"><el-input-number v-model="form.resource_id" :min="1" class="w-full" /></el-form-item>
        <el-form-item label="资源名称"><el-input v-model="form.resource_name" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="dlgVisible=false">取消</el-button><el-button type="primary" @click="handleSubmit" :loading="submitting">共享</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'; import { ElMessage, ElMessageBox } from 'element-plus'
import { workspaceService } from '@/services'; import { RESOURCE_TYPE_OPTIONS } from '@/constants/collaboration'
import { PERMISSIONS } from '@/constants/permissions'; import { useAuthStore } from '@/stores/auth'
const props = defineProps({ workspaceId: { type: Number, required: true } })
const auth = useAuthStore(); const { hasPermission } = auth
const resources = ref([]); const loading = ref(false); const submitting = ref(false)
const dlgVisible = ref(false); const form = reactive({ resource_type: 'dashboard', resource_id: 1, resource_name: '' })

async function fetch() { loading.value = true; try { const res = await workspaceService.listResources(props.workspaceId); resources.value = res.items || [] } catch { } finally { loading.value = false } }
function resetForm() { Object.assign(form, { resource_type: 'dashboard', resource_id: 1, resource_name: '' }) }
function openAdd() { dlgVisible.value = true }
async function handleSubmit() { if (!form.resource_name.trim()) return; submitting.value = true; try { await workspaceService.createResource(props.workspaceId, { ...form }); ElMessage.success('已共享'); dlgVisible.value = false; fetch() } catch { } finally { submitting.value = false } }
async function handleDelete(r) { try { await ElMessageBox.confirm(`取消共享「${r.resource_name}」？`, '确认', { type: 'warning' }); await workspaceService.deleteResource(props.workspaceId, r.id); ElMessage.success('已取消'); fetch() } catch (e) { if (e !== 'cancel') {} } }
function typeLabel(t) { return RESOURCE_TYPE_OPTIONS.find(o => o.value === t)?.label || t }
function fmt(iso) { return iso ? new Date(iso).toLocaleDateString('zh-CN') : '-' }
onMounted(() => fetch())
</script>
<style scoped>.rp-root{display:flex;flex-direction:column;gap:12px}.rp-bar{display:flex;gap:8px}.w-full{width:100%}</style>
