<template>
  <div class="page-container">
    <div class="page-header">
      <h1>报告版本管理</h1>
      <p>为分析看板保存版本快照、对比差异、一键回滚。</p>
    </div>

    <el-card shadow="never" class="section-card">
      <template #header><span class="card-title">选择看板</span></template>
      <div v-if="loadingDashboards" class="empty">加载中…</div>
      <div v-else class="ws-list">
        <button
          v-for="d in dashboards" :key="d.id"
          :class="['chip', { active: selectedDbId === d.id }]"
          @click="selectDb(d)"
        >{{ d.name }} <small>#{{ d.id }}</small></button>
      </div>
      <div v-if="!dashboards.length && !loadingDashboards" class="empty">暂无看板，请先到「分析看板」创建。</div>
    </el-card>

    <template v-if="selectedDbId">
      <el-card shadow="never" class="section-card">
        <template #header>
          <div class="card-head">
            <span class="card-title">版本列表 ({{ versions.length }})</span>
            <el-button type="primary" size="small" :disabled="saving" @click="saveVersion">
              {{ saving ? '保存中…' : '保存当前为新版本' }}
            </el-button>
          </div>
        </template>
        <el-input v-model="note" placeholder="版本说明（可选）" clearable style="max-width:400px;margin-bottom:12px" />
        <div v-if="!versions.length && !loadingVersions" class="empty">暂无版本</div>
        <template v-else>
          <el-table :data="versions" stripe size="small" empty-text="暂无版本">
            <el-table-column label="版本号" width="100">
              <template #default="{ row }">v{{ row.version_no }}</template>
            </el-table-column>
            <el-table-column prop="note" label="说明" min-width="120" />
            <el-table-column prop="created_by" label="创建人" width="100" />
            <el-table-column prop="created_at" label="时间" width="160" />
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="{ row }">
                <el-button link type="primary" size="small" @click="diff(row)">与当前对比</el-button>
                <el-button link type="danger" size="small" @click="rollback(row)">回滚到此版本</el-button>
              </template>
            </el-table-column>
          </el-table>
        </template>
      </el-card>

      <el-card v-if="diffResult" shadow="never" class="section-card">
        <h2>差异结果 — v{{ diffResult.left.version_no }} vs {{ diffResult.right.version_no }}</h2>
        <h3>字段变化</h3>
        <pre class="diff">{{ JSON.stringify(diffResult.fields, null, 2) || '{}' }}</pre>
        <h3>组件变化</h3>
        <div class="kv">
          <div><label>新增</label><b>{{ diffResult.widgets.added.length }}</b></div>
          <div><label>删除</label><b>{{ diffResult.widgets.removed.length }}</b></div>
          <div><label>修改</label><b>{{ diffResult.widgets.changed.length }}</b></div>
        </div>
      </el-card>

      <div v-if="msg" :class="['msg', msgOk ? 'ok' : 'err']">{{ msg }}</div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { analyticsService } from '@/services'

const dashboards = ref([])
const loadingDashboards = ref(false)
const selectedDbId = ref(null)
const versions = ref([])
const loadingVersions = ref(false)
const note = ref('')
const saving = ref(false)
const diffResult = ref(null)
const msg = ref(''); const msgOk = ref(false)

async function loadDashboards() {
  loadingDashboards.value = true
  try {
    const r = await analyticsService.listDashboards({ page: 1, page_size: 50 })
    dashboards.value = r?.items || []
    if (dashboards.value.length && !selectedDbId.value) {
      selectDb(dashboards.value[0])
    }
  } catch (_) { dashboards.value = [] } finally { loadingDashboards.value = false }
}

async function selectDb(d) {
  selectedDbId.value = d.id
  diffResult.value = null
  msg.value = ''
  await loadVersions()
}

async function loadVersions() {
  loadingVersions.value = true
  try {
    const r = await analyticsService.listVersions(selectedDbId.value)
    versions.value = r?.items || []
  } catch (_) { versions.value = [] } finally { loadingVersions.value = false }
}

async function saveVersion() {
  saving.value = true; msg.value = ''
  try {
    await analyticsService.saveVersion(selectedDbId.value, { note: note.value })
    msgOk.value = true; msg.value = '版本已保存'
    note.value = ''
    await loadVersions()
  } catch (e) {
    msgOk.value = false; msg.value = e?.message || '保存失败'
  } finally { saving.value = false }
}

async function diff(v) {
  msg.value = ''
  try {
    diffResult.value = await analyticsService.diffVersion(selectedDbId.value, v.id)
  } catch (e) {
    msgOk.value = false; msg.value = e?.message || '差异查询失败'
  }
}

async function rollback(v) {
  if (!confirm(`确认回滚到 v${v.version_no}？当前状态会自动保存为新版本。`)) return
  msg.value = ''
  try {
    const r = await analyticsService.rollbackVersion(selectedDbId.value, v.id)
    msgOk.value = true
    msg.value = `已回滚到 v${v.version_no}，当前状态备份为 v${r?.auto_backup_version}`
    await loadVersions()
  } catch (e) {
    msgOk.value = false; msg.value = e?.message || '回滚失败'
  }
}

onMounted(loadDashboards)
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; display: block; gap: 0; }
.page-header { margin-bottom: 12px; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }

.card-title { font-size: 14px; font-weight: 600; color: #1f2937; }
.section-card { margin-bottom: 8px; border: 1px solid #e5e7eb; border-radius: 6px; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__header) { padding: 10px 16px; border-bottom: 1px solid #f3f4f6; }
.section-card :deep(.el-card__body) { padding: 16px; }
.section-card h2 { font-size: 15px; font-weight: 600; margin: 0 0 12px; color: #1f2937; }
.section-card h3 { font-size: 13px; font-weight: 600; margin: 12px 0 6px; color: #374151; }
.card-head { display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; }
.btn { padding:6px 14px; border-radius:6px; border:none; cursor:pointer; font-size:13px; }
.btn-primary { background:#2563eb; color:#fff; }
.btn-primary:disabled { opacity:.5; cursor:not-allowed; }
.empty { color:#9ca3af; font-size:13px; padding:16px 0; text-align:center; }
.ws-list { display:flex; flex-wrap:wrap; gap:8px; }
.chip { background:#F3F4F6; color:#374151; border:1px solid transparent; padding:6px 12px; border-radius:18px; font-size:13px; cursor:pointer; }
.chip small { color:#9ca3af; margin-left:6px; }
.chip.active { background:#DBEAFE; color:#1E40AF; border-color:#93C5FD; }
.tbl { width:100%; border-collapse:collapse; font-size:13px; }
.tbl th, .tbl td { padding:8px 10px; text-align:left; border-bottom:1px solid #f3f4f6; }
.tbl th { color:#6b7280; font-weight:500; background:#f9fafb; }
.btn-link { background:transparent; border:none; color:#2563eb; cursor:pointer; font-size:12px; margin-right:8px; }
.form-input { padding:6px 10px; border:1px solid #e5e7eb; border-radius:6px; font-size:13px; box-sizing:border-box; }
.diff { background:#0F172A; color:#E2E8F0; padding:12px; border-radius:6px; font-size:12px; overflow:auto; max-height:240px; }
.kv { display:flex; gap:24px; }
.kv > div label { display:block; font-size:11px; color:#6b7280; }
.kv > div b { font-size:16px; font-weight:600; }
.msg { margin-top:8px; font-size:13px; padding:6px 10px; border-radius:4px; }
.msg.ok { background:#DCFCE7; color:#166534; }
.msg.err { background:#FEE2E2; color:#B91C1C; }
.op { white-space:nowrap; }
</style>
