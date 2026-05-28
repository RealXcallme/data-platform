<template>
  <div class="page-container">
    <div class="page-header">
      <div class="page-header-text">
        <h1>用户权限</h1>
        <p>管理用户角色、数据权限、资源访问范围与权限生效状态</p>
      </div>
      <el-button :loading="loading" @click="loadAll">刷新</el-button>
    </div>

    <div v-if="loadError" class="error-banner">{{ loadError }}</div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">用户列表 ({{ users.length }} / {{ usersTotal }})</span>
      </template>
      <div v-if="!users.length && !loading" class="empty">暂无用户</div>
      <table v-else class="data-table">
        <thead>
          <tr>
            <th>ID</th><th>用户名</th><th>邮箱</th><th>角色</th>
            <th>状态</th><th>权限数</th><th>最近登录</th><th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in users" :key="u.id" :class="{ 'row-active': selectedUserId === u.id }">
            <td>#{{ u.id }}</td>
            <td>{{ u.username }}</td>
            <td>{{ u.email || '-' }}</td>
            <td><span :class="['status-tag', u.role]">{{ u.role }}</span></td>
            <td>{{ u.is_active ? '启用' : '禁用' }}</td>
            <td>{{ rolePermCount(u.role) }}</td>
            <td>{{ u.last_login || '-' }}</td>
            <td class="op-col">
              <el-button link type="primary" size="small" @click="viewDetail(u)">查看权限</el-button>
              <el-button v-if="canEdit" link type="primary" size="small" @click="openEdit(u)">编辑</el-button>
              <span v-else class="link-disabled">编辑</span>
            </td>
          </tr>
        </tbody>
      </table>
    </el-card>

    <el-card v-if="editing" shadow="never" class="section-card">
      <template #header>
        <span class="card-title">编辑 — #{{ editing.id }} {{ editing.username }}</span>
      </template>
      <el-form label-position="top" label-width="auto" class="form-grid">
        <el-form-item label="角色">
          <el-select v-model="editForm.role" class="w-full">
            <el-option label="admin（系统管理员）" value="admin" />
            <el-option label="developer（开发者）" value="developer" />
            <el-option label="viewer（只读）" value="viewer" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="editForm.is_active" class="w-full">
            <el-option label="启用" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
      </el-form>
      <div class="actions">
        <el-button @click="editing = null">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveEdit">保存</el-button>
      </div>
      <div v-if="editMsg" :class="['msg', editOk ? 'ok' : 'err']">{{ editMsg }}</div>
    </el-card>

    <el-card v-if="selectedUserId" shadow="never" class="section-card">
      <template #header>
        <span class="card-title">权限详情 — #{{ selectedUserId }} {{ selectedUser?.username }}</span>
      </template>
      <div v-if="loadingDetail" class="empty">加载中…</div>
      <div v-else-if="!detail" class="empty">无数据</div>
      <div v-else>
        <div class="kv">
          <div class="kv-item">
            <label>角色</label>
            <b>{{ detail.role }}</b>
          </div>
          <div class="kv-item">
            <label>权限数量</label>
            <b>{{ detail.permissions?.length || 0 }}</b>
          </div>
        </div>
        <ul class="perm-list">
          <li v-for="p in detail.permissions" :key="p"><code>{{ p }}</code></li>
        </ul>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">角色定义</span>
      </template>
      <div v-if="!roles.length && !loading" class="empty">暂无角色</div>
      <div v-else class="role-grid">
        <div v-for="r in roles" :key="r.name" class="role-card">
          <div class="role-head">
            <span class="role-name">{{ r.label }}</span>
            <code class="role-code">{{ r.name }}</code>
          </div>
          <div class="role-count">{{ r.permission_count }} 条权限</div>
        </div>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">最近安全审计</span>
      </template>
      <div v-if="!auditLogs.length && !loading" class="empty">暂无安全审计记录</div>
      <table v-else class="data-table">
        <thead>
          <tr><th>时间</th><th>用户</th><th>角色</th><th>方法</th><th>路径</th><th>状态</th></tr>
        </thead>
        <tbody>
          <tr v-for="a in auditLogs" :key="a.id">
            <td>{{ a.created_at }}</td>
            <td>{{ a.operator || '-' }}</td>
            <td>{{ a.role || '-' }}</td>
            <td>{{ a.method }}</td>
            <td><code>{{ a.path }}</code></td>
            <td><span :class="['status-tag', a.status]">{{ a.status }}</span></td>
          </tr>
        </tbody>
      </table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted } from 'vue'
import { securityService } from '@/services'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const canEdit = computed(() => auth.isSuperuser)

const users = ref([])
const usersTotal = ref(0)
const roles = ref([])
const auditLogs = ref([])
const loading = ref(false)
const loadError = ref('')

const selectedUserId = ref(null)
const selectedUser = ref(null)
const detail = ref(null)
const loadingDetail = ref(false)

const editing = ref(null)
const editForm = reactive({ role: 'viewer', is_active: true })
const saving = ref(false)
const editMsg = ref('')
const editOk = ref(false)

function rolePermCount(role) {
  const r = roles.value.find(x => x.name === role)
  return r ? r.permission_count : '-'
}

async function loadAll() {
  loading.value = true; loadError.value = ''
  try {
    const [u, r, a] = await Promise.allSettled([
      securityService.listUsers({ page: 1, page_size: 50 }),
      securityService.listRoles(),
      securityService.audit({ page: 1, page_size: 20 }),
    ])
    if (u.status === 'fulfilled') {
      users.value = u.value?.items || []
      usersTotal.value = u.value?.total || users.value.length
    } else { users.value = [] }
    roles.value = (r.status === 'fulfilled' ? (r.value?.roles || r.value?.items || []) : []).map(x => ({
      name: x.role || x.name, label: x.label || x.role || x.name,
      permission_count: x.permission_count ?? (x.permissions?.length || 0),
    }))
    auditLogs.value = a.status === 'fulfilled' ? (a.value?.items || []) : []
    const failed = [u, r, a].filter(x => x.status === 'rejected')
    if (failed.length) loadError.value = `${failed.length} 项数据加载失败（可能权限不足）`
  } finally { loading.value = false }
}

async function viewDetail(u) {
  selectedUserId.value = u.id
  selectedUser.value = u
  detail.value = null
  loadingDetail.value = true
  try {
    detail.value = await securityService.userPermissions(u.id)
  } catch (e) { detail.value = null } finally { loadingDetail.value = false }
}

function openEdit(u) {
  editing.value = u
  editForm.role = u.role
  editForm.is_active = u.is_active
  editMsg.value = ''
}

async function saveEdit() {
  if (!editing.value) return
  saving.value = true; editMsg.value = ''
  try {
    await securityService.updateUserRole(editing.value.id, {
      role: editForm.role,
      is_active: editForm.is_active,
    })
    editOk.value = true; editMsg.value = '已保存'
    editing.value = null
    await loadAll()
  } catch (e) {
    editOk.value = false
    editMsg.value = e?.message || '保存失败'
  } finally { saving.value = false }
}

onMounted(loadAll)
</script>

<style scoped>
.page-container {
  padding: 24px;
  min-height: calc(100vh - 56px);
  background: #f5f7fa;
  display: block;
  gap: 0;
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 20px;
}

.page-header-text {
  flex: 1;
}

.page-header h1 {
  font-size: 22px;
  font-weight: 600;
  margin: 0 0 4px;
  color: #1f2937;
}

.page-header p {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
}

.error-banner {
  background: #fef2f2;
  color: #b91c1c;
  padding: 10px 16px;
  border: 1px solid #fecaca;
  border-radius: 8px;
  margin-bottom: 16px;
  font-size: 13px;
}

.section-card {
  margin-bottom: 8px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  background: #ffffff;
  box-shadow: 0 1px 2px rgba(0,0,0,.03);
}

.section-card :deep(.el-card__header) {
  padding: 10px 16px;
  border-bottom: 1px solid #f3f4f6;
}

.section-card :deep(.el-card__body) {
  padding: 16px;
}

.card-title {
  font-size: 13px;
  font-weight: 600;
  color: #1f2937;
}

.empty {
  color: #9ca3af;
  font-size: 13px;
  padding: 16px 0;
  text-align: center;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.data-table th,
.data-table td {
  padding: 10px 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
}

.data-table th {
  color: #374151;
  font-weight: 600;
  font-size: 13px;
  background: #f9fafb;
}

.data-table td {
  color: #374151;
}

.data-table tbody tr:hover {
  background: #fafafa;
}

.data-table .row-active {
  background: #eff6ff;
}

.data-table .row-active:hover {
  background: #dbeafe;
}

.data-table code {
  background: #f3f4f6;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
  color: #6b7280;
}

.op-col {
  white-space: nowrap;
}

.link-disabled {
  font-size: 12px;
  color: #9ca3af;
  cursor: not-allowed;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}

.form-grid :deep(.el-form-item) {
  margin-bottom: 0;
}

.form-grid :deep(.el-form-item__label) {
  font-size: 12px;
  color: #6b7280;
}

.w-full {
  width: 100%;
}

.actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  margin-top: 16px;
}

.msg {
  margin-top: 12px;
  font-size: 13px;
  padding: 8px 12px;
  border-radius: 6px;
}

.msg.ok {
  background: #dcfce7;
  color: #166534;
}

.msg.err {
  background: #fee2e2;
  color: #b91c1c;
}

.status-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
  line-height: 1.6;
}

.status-tag.admin {
  background: #dbeafe;
  color: #1e40af;
}

.status-tag.developer {
  background: #dcfce7;
  color: #166534;
}

.status-tag.viewer {
  background: #f3f4f6;
  color: #374151;
}

.status-tag.success {
  background: #dcfce7;
  color: #166534;
}

.status-tag.failed {
  background: #fee2e2;
  color: #b91c1c;
}

.kv {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.kv-item label {
  display: block;
  font-size: 11px;
  color: #6b7280;
}

.kv-item b {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
}

.perm-list {
  margin: 0;
  padding: 0 0 0 18px;
  max-height: 240px;
  overflow: auto;
  column-count: 2;
  column-gap: 24px;
}

.perm-list li {
  font-size: 12px;
  margin: 2px 0;
  break-inside: avoid;
}

.perm-list code {
  background: #f3f4f6;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 11px;
  color: #6b7280;
}

.role-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.role-card {
  background: #f9fafb;
  border: 1px solid #f3f4f6;
  border-radius: 8px;
  padding: 14px 16px;
}

.role-head {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 4px;
}

.role-name {
  font-weight: 600;
  font-size: 14px;
  color: #1f2937;
}

.role-code {
  font-size: 11px;
  color: #9ca3af;
  background: transparent;
  padding: 0;
}

.role-count {
  font-size: 12px;
  color: #1677ff;
}
</style>
