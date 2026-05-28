<template>
  <div class="page-container">
    <div class="page-header">
      <h1>协作空间</h1>
      <p>选择工作空间后查看公告、评论、协作任务与共享资源。</p>
    </div>

    <el-button type="default" :disabled="loading" @click="loadWorkspaces" style="margin-bottom:16px">
      <el-icon><Refresh /></el-icon>
      {{ loading ? '加载中…' : '刷新工作空间' }}
    </el-button>

    <div v-if="loadError" class="error-banner">{{ loadError }}</div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">工作空间</span>
      </template>
      <div v-if="!workspaces.length && !loading" class="empty">
        暂无工作空间，请前往「团队协同」页面创建。
      </div>
      <div v-else class="ws-list">
        <button
          v-for="ws in workspaces" :key="ws.id"
          :class="['ws-chip', { active: selectedWsId === ws.id }]"
          @click="selectWs(ws)"
        >
          {{ ws.name }}
          <small>#{{ ws.id }}</small>
        </button>
      </div>
    </el-card>

    <template v-if="selectedWs">
      <el-card shadow="never" class="section-card">
        <template #header>
          <div class="card-head">
            <span class="card-title">公告 ({{ announcements.length }})</span>
            <span class="ro">V1.0 发布功能请使用「团队协同 → 工作空间详情」</span>
          </div>
        </template>
        <div v-if="!announcements.length && !loadingSub" class="empty">暂无公告</div>
        <ul v-else class="ann-list">
          <li v-for="a in announcements" :key="a.id">
            <div class="ann-title">{{ a.title }}</div>
            <div class="ann-meta">
              发布人：{{ a.author || a.created_by || '-' }} ·
              {{ a.created_at || '-' }}
              <span v-if="a.priority"> · 优先级 {{ a.priority }}</span>
            </div>
            <div v-if="a.content" class="ann-content">{{ a.content }}</div>
          </li>
        </ul>
      </el-card>

      <el-card shadow="never" class="section-card">
        <template #header>
          <span class="card-title">评论 ({{ comments.length }})</span>
        </template>
        <div v-if="!comments.length && !loadingSub" class="empty">暂无评论</div>
        <ul v-else class="cmt-list">
          <li v-for="c in comments" :key="c.id">
            <div class="cmt-meta">{{ c.author || c.user || '-' }} · {{ c.created_at }}</div>
            <div class="cmt-body">{{ c.content }}</div>
          </li>
        </ul>
      </el-card>

      <el-card shadow="never" class="section-card">
        <template #header>
          <span class="card-title">协作任务 ({{ tasks.length }})</span>
        </template>
        <div v-if="!tasks.length && !loadingSub" class="empty">暂无任务</div>
        <template v-else>
          <el-table :data="tasks" stripe size="small" empty-text="暂无任务">
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="title" label="标题" min-width="160" />
            <el-table-column prop="assignee" label="负责人" width="120" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag size="small" :type="row.status === 'done' || row.status === 'completed' ? 'success' : row.status === 'doing' ? 'warning' : 'info'">
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="due_date" label="截止" width="120" />
          </el-table>
        </template>
      </el-card>

      <el-card shadow="never" class="section-card">
        <template #header>
          <span class="card-title">共享资源 ({{ resources.length }})</span>
        </template>
        <div v-if="!resources.length && !loadingSub" class="empty">暂无共享资源</div>
        <template v-else>
          <el-table :data="resources" stripe size="small" empty-text="暂无资源">
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="name" label="名称" min-width="140" />
            <el-table-column prop="resource_type" label="类型" width="100" />
            <el-table-column prop="shared_by" label="共享人" width="120" />
            <el-table-column prop="created_at" label="时间" width="160" />
          </el-table>
        </template>
      </el-card>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { workspaceService } from '@/services'
import { Refresh } from '@element-plus/icons-vue'

const workspaces = ref([])
const selectedWsId = ref(null)
const selectedWs = ref(null)

const announcements = ref([])
const comments = ref([])
const tasks = ref([])
const resources = ref([])

const loading = ref(false)
const loadingSub = ref(false)
const loadError = ref('')

async function loadWorkspaces() {
  loading.value = true; loadError.value = ''
  try {
    const r = await workspaceService.list({ page: 1, page_size: 50 })
    workspaces.value = r?.items || []
    if (workspaces.value.length && !selectedWsId.value) {
      selectWs(workspaces.value[0])
    }
  } catch (e) {
    workspaces.value = []
    loadError.value = e?.message || '加载工作空间失败'
  } finally { loading.value = false }
}

function selectWs(ws) {
  selectedWsId.value = ws.id
  selectedWs.value = ws
  loadAggregated(ws.id)
}

async function loadAggregated(id) {
  loadingSub.value = true
  try {
    const [an, cm, tk, rs] = await Promise.allSettled([
      workspaceService.listAnnouncements(id, { page: 1, page_size: 20 }),
      workspaceService.listComments(id, { page: 1, page_size: 20 }),
      workspaceService.listTasks(id, { page: 1, page_size: 20 }),
      workspaceService.listResources(id),
    ])
    announcements.value = an.status === 'fulfilled' ? (an.value?.items || an.value || []) : []
    comments.value      = cm.status === 'fulfilled' ? (cm.value?.items || cm.value || []) : []
    tasks.value         = tk.status === 'fulfilled' ? (tk.value?.items || tk.value || []) : []
    resources.value     = rs.status === 'fulfilled' ? (rs.value?.items || rs.value || []) : []
  } finally { loadingSub.value = false }
}

onMounted(loadWorkspaces)
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; display: block; gap: 0; }
.page-header { margin-bottom: 0; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }

.card-title { font-size: 14px; font-weight: 600; color: #1f2937; }
.btn { padding:6px 14px; border-radius:6px; border:none; cursor:pointer; font-size:13px; }
.btn-secondary:disabled { opacity:.5; cursor:not-allowed; }
.section-card { margin-bottom: 8px; border: 1px solid #e5e7eb; border-radius: 6px; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__header) { padding: 10px 16px; border-bottom: 1px solid #f3f4f6; }
.section-card :deep(.el-card__body) { padding: 16px; }
.card-head { display: flex; justify-content: space-between; align-items: center; }
.error-banner { background: #FEF2F2; color: #B91C1C; padding: 8px 12px; border-radius: 6px; margin-bottom: 12px; font-size: 13px; }
.empty { color:#9ca3af; font-size:13px; padding:16px 0; text-align:center; }

.ws-list { display:flex; flex-wrap:wrap; gap:8px; }
.ws-chip {
  background:#F3F4F6; color:#374151; border:1px solid transparent;
  padding:8px 14px; border-radius:20px; font-size:13px; cursor:pointer;
}
.ws-chip small { color:#9ca3af; margin-left:6px; }
.ws-chip.active { background:#DBEAFE; color:#1E40AF; border-color:#93C5FD; }

.ann-list, .cmt-list { list-style:none; margin:0; padding:0; }
.ann-list li { padding:10px 0; border-bottom:1px solid #f3f4f6; }
.ann-title { font-weight:600; font-size:14px; color:#1f2937; margin-bottom:4px; }
.ann-meta  { font-size:12px; color:#6b7280; }
.ann-content { font-size:13px; color:#374151; margin-top:6px; line-height:1.5; }
.cmt-list li { padding:8px 0; border-bottom:1px solid #f3f4f6; }
.cmt-meta { font-size:12px; color:#9ca3af; }
.cmt-body { font-size:13px; color:#1f2937; margin-top:2px; }

.tbl { width:100%; border-collapse:collapse; font-size:13px; }
.tbl th, .tbl td { padding:8px 10px; text-align:left; border-bottom:1px solid #f3f4f6; }
.tbl th { color:#6b7280; font-weight:500; background:#f9fafb; }
.tbl td.todo { color:#0EA5E9; }
.tbl td.doing { color:#D97706; }
.tbl td.done, .tbl td.completed { color:#16A34A; }
</style>
