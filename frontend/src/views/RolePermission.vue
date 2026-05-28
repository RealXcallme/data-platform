<template>
  <div class="page-container">
    <div class="page-header">
      <div class="page-header-text">
        <h1>角色权限</h1>
        <p>管理系统角色、菜单权限、操作权限与权限矩阵</p>
      </div>
      <el-button :loading="loading" @click="loadAll">刷新</el-button>
    </div>

    <div v-if="loadError" class="error-banner">{{ loadError }}</div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">角色列表 ({{ roles.length }})</span>
      </template>
      <div v-if="!roles.length && !loading" class="empty">暂无角色</div>
      <div v-else class="role-grid">
        <div v-for="r in roles" :key="r.name" class="role-card">
          <div class="role-head">
            <span class="role-name">{{ r.label }}</span>
            <code class="role-code">{{ r.name }}</code>
          </div>
          <div class="role-count">{{ r.permission_count }} 条权限</div>
          <details>
            <summary>查看权限列表</summary>
            <ul class="perm-list">
              <li v-for="p in r.permissions" :key="p"><code>{{ p }}</code></li>
            </ul>
          </details>
        </div>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">权限矩阵 ({{ users.length }} / {{ usersTotal }})</span>
          <span v-if="!canManageUsers" class="ro-badge">只读视图</span>
        </div>
      </template>
      <div v-if="!users.length && !loading" class="empty">暂无用户</div>
      <table v-else class="data-table">
        <thead>
          <tr><th>ID</th><th>用户名</th><th>邮箱</th><th>角色</th><th>状态</th><th>最近登录</th></tr>
        </thead>
        <tbody>
          <tr v-for="u in users" :key="u.id">
            <td>#{{ u.id }}</td>
            <td>{{ u.username }}</td>
            <td>{{ u.email || '-' }}</td>
            <td>
              <span :class="['status-tag', u.role]">{{ u.role }}</span>
            </td>
            <td>{{ u.is_active ? '启用' : '禁用' }}</td>
            <td>{{ u.last_login || '-' }}</td>
          </tr>
        </tbody>
      </table>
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
import { ref, computed, onMounted } from 'vue'
import { securityService } from '@/services'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const roles = ref([])
const users = ref([])
const usersTotal = ref(0)
const auditLogs = ref([])
const loading = ref(false)
const loadError = ref('')

const canManageUsers = computed(() => auth.isAdmin)

async function loadAll() {
  loading.value = true; loadError.value = ''
  try {
    const [r, u, a] = await Promise.allSettled([
      securityService.listRoles(),
      securityService.listUsers({ page: 1, page_size: 50 }),
      securityService.audit({ page: 1, page_size: 20 }),
    ])
    roles.value = (r.status === 'fulfilled' ? (r.value?.roles || []) : []).map(x => ({
      name: x.role || x.name, label: x.label || x.role || x.name,
      permission_count: x.permission_count ?? (x.permissions?.length || 0),
      permissions: x.permissions || [],
    }))
    if (u.status === 'fulfilled') {
      users.value = u.value?.items || []
      usersTotal.value = u.value?.total || users.value.length
    }
    auditLogs.value = a.status === 'fulfilled' ? (a.value?.items || []) : []
    const failed = [r, u, a].filter(x => x.status === 'rejected')
    if (failed.length) loadError.value = `${failed.length} 项数据加载失败（可能权限不足）`
  } finally { loading.value = false }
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

.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.ro-badge {
  font-size: 11px;
  color: #9ca3af;
  padding: 2px 8px;
  background: #f3f4f6;
  border-radius: 4px;
}

.empty {
  color: #9ca3af;
  font-size: 13px;
  padding: 16px 0;
  text-align: center;
}

.role-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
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
  margin-bottom: 6px;
}

.role-card details {
  font-size: 12px;
}

.role-card details summary {
  cursor: pointer;
  color: #374151;
}

.perm-list {
  margin: 6px 0 0;
  padding: 0 0 0 16px;
  max-height: 160px;
  overflow: auto;
}

.perm-list li {
  margin: 2px 0;
}

.perm-list code {
  background: #fff;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 11px;
  color: #6b7280;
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

.data-table code {
  background: #f3f4f6;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
  color: #6b7280;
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
</style>
