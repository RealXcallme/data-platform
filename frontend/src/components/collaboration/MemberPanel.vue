<template>
  <div class="mp-root">
    <div class="mp-bar" v-if="hasPermission(PERMISSIONS.WORKSPACE_MANAGE_MEMBERS)">
      <el-input v-model="newUsername" placeholder="用户名" size="small" class="mp-input" @keyup.enter="addMember" />
      <el-select v-model="newRole" size="small" class="mp-role">
        <el-option v-for="r in MEMBER_ROLE_OPTIONS" :key="r.value" :label="r.label" :value="r.value" />
      </el-select>
      <el-button size="small" type="primary" @click="addMember" :loading="adding">添加</el-button>
    </div>
    <el-table :data="members" stripe size="small" v-loading="loading" empty-text="暂无成员">
      <el-table-column prop="username" label="用户" />
      <el-table-column label="角色" width="90"><template #default="{ row }"><el-tag size="small">{{ roleLabel(row.role) }}</el-tag></template></el-table-column>
      <el-table-column prop="joined_at" label="加入时间" width="150"><template #default="{ row }">{{ fmt(row.joined_at) }}</template></el-table-column>
      <el-table-column label="操作" width="70" v-if="hasPermission(PERMISSIONS.WORKSPACE_MANAGE_MEMBERS)">
        <template #default="{ row }"><el-button link type="danger" size="small" @click="removeMember(row)" :disabled="row.role==='owner'">移除</el-button></template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'; import { ElMessage, ElMessageBox } from 'element-plus'
import { workspaceService } from '@/services'; import { MEMBER_ROLE_OPTIONS } from '@/constants/collaboration'
import { PERMISSIONS } from '@/constants/permissions'; import { useAuthStore } from '@/stores/auth'

const props = defineProps({ workspaceId: { type: Number, required: true } })
const auth = useAuthStore(); const { hasPermission } = auth
const members = ref([]); const loading = ref(false); const adding = ref(false)
const newUsername = ref(''); const newRole = ref('member')

async function fetch() { loading.value = true; try { const res = await workspaceService.listMembers(props.workspaceId); members.value = res.items || [] } catch { members.value = [] } finally { loading.value = false } }
async function addMember() { if (!newUsername.value.trim()) return; adding.value = true; try { await workspaceService.addMember(props.workspaceId, { username: newUsername.value.trim(), role: newRole.value }); ElMessage.success('已添加'); newUsername.value = ''; fetch() } catch { } finally { adding.value = false } }
async function removeMember(row) { try { await ElMessageBox.confirm(`移除 ${row.username}？`, '确认', { type: 'warning' }); await workspaceService.removeMember(props.workspaceId, row.id); ElMessage.success('已移除'); fetch() } catch (e) { if (e !== 'cancel') {} } }
function roleLabel(r) { return MEMBER_ROLE_OPTIONS.find(o => o.value === r)?.label || r }
function fmt(iso) { return iso ? new Date(iso).toLocaleDateString('zh-CN') : '-' }
onMounted(() => fetch())
</script>

<style scoped>
.mp-root { display: flex; flex-direction: column; gap: 12px; }
.mp-bar { display: flex; gap: 8px; align-items: center; }
.mp-input { width: 160px; } .mp-role { width: 110px; }
</style>
