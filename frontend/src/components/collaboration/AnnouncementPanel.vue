<template>
  <div class="ap-root">
    <div class="ap-bar" v-if="hasPermission(PERMISSIONS.WORKSPACE_UPDATE)">
      <el-button type="primary" size="small" @click="openCreate">发布公告</el-button>
    </div>
    <div v-loading="loading">
      <div v-for="a in announcements" :key="a.id" class="ap-card" :class="{ pinned: a.pinned }">
        <div class="ap-header">
          <span class="ap-title">{{ a.pinned ? '📌 ' : '' }}{{ a.title }}</span>
          <span class="ap-meta">{{ a.author }} · {{ fmt(a.created_at) }}</span>
        </div>
        <div class="ap-content" v-if="a.content">{{ a.content }}</div>
        <div class="ap-actions" v-if="hasPermission(PERMISSIONS.WORKSPACE_UPDATE)">
          <el-button link size="small" @click="openEdit(a)">编辑</el-button>
          <el-button link size="small" @click="togglePin(a)">{{ a.pinned ? '取消置顶' : '置顶' }}</el-button>
          <el-button link type="danger" size="small" @click="handleDelete(a)">删除</el-button>
        </div>
      </div>
      <el-empty v-if="!announcements.length" description="暂无公告" :image-size="60" />
    </div>

    <el-dialog v-model="dlgVisible" :title="dlgMode==='edit'?'编辑公告':'发布公告'" width="500px" @closed="resetForm">
      <el-form :model="form" label-width="60px">
        <el-form-item label="标题"><el-input v-model="form.title" placeholder="公告标题" /></el-form-item>
        <el-form-item label="内容"><el-input v-model="form.content" type="textarea" :rows="4" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dlgVisible=false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">{{ dlgMode==='edit'?'保存':'发布' }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'; import { ElMessage, ElMessageBox } from 'element-plus'
import { workspaceService } from '@/services'; import { PERMISSIONS } from '@/constants/permissions'; import { useAuthStore } from '@/stores/auth'
const props = defineProps({ workspaceId: { type: Number, required: true } })
const auth = useAuthStore(); const { hasPermission } = auth
const announcements = ref([]); const loading = ref(false); const submitting = ref(false)
const dlgVisible = ref(false); const dlgMode = ref('create'); const editId = ref(null)
const form = reactive({ title: '', content: '' })

async function fetch() { loading.value = true; try { const res = await workspaceService.listAnnouncements(props.workspaceId); announcements.value = res.items || [] } catch { } finally { loading.value = false } }
function resetForm() { form.title = ''; form.content = ''; editId.value = null }
function openCreate() { dlgMode.value = 'create'; dlgVisible.value = true }
function openEdit(a) { dlgMode.value = 'edit'; editId.value = a.id; form.title = a.title; form.content = a.content; dlgVisible.value = true }
async function handleSubmit() { if (!form.title.trim()) return; submitting.value = true; try { if (dlgMode.value === 'edit') { await workspaceService.updateAnnouncement(props.workspaceId, editId.value, { ...form }) } else { await workspaceService.createAnnouncement(props.workspaceId, { ...form }) }; ElMessage.success(dlgMode.value==='edit'?'已更新':'已发布'); dlgVisible.value = false; fetch() } catch { } finally { submitting.value = false } }
async function togglePin(a) { try { await workspaceService.updateAnnouncement(props.workspaceId, a.id, { pinned: !a.pinned }); ElMessage.success(a.pinned ? '已取消置顶' : '已置顶'); fetch() } catch { } }
async function handleDelete(a) { try { await ElMessageBox.confirm(`删除「${a.title}」？`, '确认', { type: 'warning' }); await workspaceService.deleteAnnouncement(props.workspaceId, a.id); ElMessage.success('已删除'); fetch() } catch (e) { if (e !== 'cancel') {} } }
function fmt(iso) { return iso ? new Date(iso).toLocaleDateString('zh-CN') : '-' }
onMounted(() => fetch())
</script>

<style scoped>
.ap-root{display:flex;flex-direction:column;gap:12px}.ap-bar{display:flex;gap:8px}
.ap-card{padding:12px;border:1px solid #E5E7EB;border-radius:8px;background:#FFF}
.ap-card.pinned{background:#FFFBEB;border-color:#FDE68A}
.ap-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}
.ap-title{font-weight:500;font-size:14px}.ap-meta{font-size:12px;color:#9CA3AF}
.ap-content{font-size:13px;color:#6B7280;margin-bottom:8px}.ap-actions{display:flex;gap:4px}
</style>
