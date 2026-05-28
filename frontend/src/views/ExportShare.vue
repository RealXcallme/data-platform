<template>
  <div class="page-container">
    <div class="page-header">
      <h1>导出与分享控制</h1>
      <p>为分析看板生成 CSV/JSON 导出记录，并创建限时分享链接。</p>
    </div>

    <section class="section-card">
      <h2>选择看板</h2>
      <div v-if="loadingDashboards" class="empty">加载中…</div>
      <div v-else class="ws-list">
        <button
          v-for="d in dashboards" :key="d.id"
          :class="['chip', { active: selectedDbId === d.id }]"
          @click="selectDb(d)"
        >{{ d.name }} <small>#{{ d.id }}</small></button>
      </div>
      <div v-if="!dashboards.length && !loadingDashboards" class="empty">暂无看板</div>
    </section>

    <template v-if="selectedDbId">
      <section class="section-card">
        <h2>导出</h2>
        <div class="filter-row">
          <label>格式：</label>
          <select v-model="exportFormat" class="form-select">
            <option value="csv">CSV</option>
            <option value="json">JSON</option>
            <option value="png">PNG（V1.0 暂不支持）</option>
            <option value="pdf">PDF（V1.0 暂不支持）</option>
          </select>
          <button class="btn btn-primary" :disabled="exporting" @click="doExport">
            {{ exporting ? '导出中…' : '生成导出' }}
          </button>
          <button class="btn btn-secondary" @click="loadExports">刷新记录</button>
        </div>
        <div v-if="exportMsg" :class="['msg', exportOk ? 'ok' : 'err']">{{ exportMsg }}</div>
        <div v-if="!exports.length && !loadingExports" class="empty">暂无导出记录</div>
        <table v-else class="tbl">
          <thead><tr><th>ID</th><th>格式</th><th>状态</th><th>大小</th><th>说明</th><th>时间</th></tr></thead>
          <tbody>
            <tr v-for="e in exports" :key="e.id">
              <td>#{{ e.id }}</td><td>{{ e.format }}</td>
              <td :class="e.status">{{ e.status }}</td>
              <td>{{ e.payload_size }} B</td>
              <td><small>{{ e.message }}</small></td>
              <td>{{ e.created_at }}</td>
            </tr>
          </tbody>
        </table>
      </section>

      <section class="section-card">
        <h2>分享</h2>
        <div class="form-grid">
          <div class="form-group">
            <label>有效期（小时）</label>
            <input v-model.number="shareForm.ttl_hours" type="number" min="1" max="720" class="form-input" />
          </div>
          <div class="form-group">
            <label>密码（可选）</label>
            <input v-model="shareForm.password" class="form-input" placeholder="留空表示无密码" />
          </div>
          <div class="form-group full">
            <label>IP 白名单（可选，逗号分隔）</label>
            <input v-model="shareForm.ip_whitelist" class="form-input" placeholder="10.0.0.1,192.168.1.0/24" />
          </div>
        </div>
        <div class="actions">
          <button class="btn btn-primary" :disabled="sharing" @click="doShare">
            {{ sharing ? '创建中…' : '生成分享链接' }}
          </button>
          <button class="btn btn-secondary" @click="loadShares">刷新</button>
        </div>
        <div v-if="shareMsg" :class="['msg', shareOk ? 'ok' : 'err']">{{ shareMsg }}</div>
        <div v-if="!shares.length && !loadingShares" class="empty">暂无分享链接</div>
        <table v-else class="tbl">
          <thead><tr><th>ID</th><th>Token</th><th>密码</th><th>过期</th><th>状态</th><th>访问次数</th><th>操作</th></tr></thead>
          <tbody>
            <tr v-for="s in shares" :key="s.id">
              <td>#{{ s.id }}</td>
              <td><code>{{ s.token.substring(0, 12) }}…</code></td>
              <td>{{ s.has_password ? '✓' : '-' }}</td>
              <td>{{ s.expires_at }}</td>
              <td>{{ s.revoked ? '已撤销' : '有效' }}</td>
              <td>{{ s.access_count }}</td>
              <td>
                <button v-if="!s.revoked" class="btn-link danger" @click="revoke(s)">撤销</button>
              </td>
            </tr>
          </tbody>
        </table>
      </section>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { analyticsService } from '@/services'

const dashboards = ref([])
const loadingDashboards = ref(false)
const selectedDbId = ref(null)

const exports = ref([])
const loadingExports = ref(false)
const exportFormat = ref('csv')
const exporting = ref(false)
const exportMsg = ref(''); const exportOk = ref(false)

const shares = ref([])
const loadingShares = ref(false)
const shareForm = reactive({ ttl_hours: 24, password: '', ip_whitelist: '' })
const sharing = ref(false)
const shareMsg = ref(''); const shareOk = ref(false)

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
  exportMsg.value = ''
  shareMsg.value = ''
  await Promise.all([loadExports(), loadShares()])
}

async function loadExports() {
  loadingExports.value = true
  try {
    const r = await analyticsService.listExports(selectedDbId.value)
    exports.value = r?.items || []
  } catch (_) { exports.value = [] } finally { loadingExports.value = false }
}

async function loadShares() {
  loadingShares.value = true
  try {
    const r = await analyticsService.listShares(selectedDbId.value)
    shares.value = r?.items || []
  } catch (_) { shares.value = [] } finally { loadingShares.value = false }
}

async function doExport() {
  exporting.value = true; exportMsg.value = ''
  try {
    const r = await analyticsService.createExport(selectedDbId.value, exportFormat.value)
    exportOk.value = r?.status === 'completed'
    if (r?.status === 'unsupported') {
      exportOk.value = false
      exportMsg.value = r.message || 'V1.0 暂不支持该格式'
    } else if (r?.status === 'completed') {
      exportMsg.value = `导出成功 (${r.payload_size} B)`
      // 直接触发浏览器下载
      if (r.payload) {
        const blob = new Blob([r.payload], { type: r.format === 'json' ? 'application/json' : 'text/csv' })
        const a = document.createElement('a')
        a.href = URL.createObjectURL(blob)
        a.download = `dashboard_${selectedDbId.value}_v${r.id}.${r.format}`
        a.click()
        URL.revokeObjectURL(a.href)
      }
    } else {
      exportOk.value = false; exportMsg.value = '导出失败'
    }
    await loadExports()
  } catch (e) {
    exportOk.value = false; exportMsg.value = e?.message || '导出失败'
  } finally { exporting.value = false }
}

async function doShare() {
  sharing.value = true; shareMsg.value = ''
  try {
    const r = await analyticsService.createShare(selectedDbId.value, { ...shareForm })
    shareOk.value = true
    shareMsg.value = `已生成分享链接 token=${r.token.substring(0, 12)}…`
    await loadShares()
  } catch (e) {
    shareOk.value = false; shareMsg.value = e?.message || '生成失败'
  } finally { sharing.value = false }
}

async function revoke(s) {
  if (!confirm(`撤销分享 #${s.id} ？`)) return
  try {
    await analyticsService.revokeShare(selectedDbId.value, s.id)
    await loadShares()
  } catch (e) { alert(e?.message || '撤销失败') }
}

onMounted(loadDashboards)
</script>

<style scoped>
.page-container { padding:16px; min-height:calc(100vh - 60px); background:#f5f7fa; }
.page-header h1 { font-size:16px; font-weight:600; margin:0; color:#1f2937; }
.page-header p { font-size:12px; color:#6b7280; margin:4px 0 16px; }
.section-card { background:#fff; border-radius:6px; padding:16px 20px; margin-bottom:8px; box-shadow:0 1px 2px rgba(0,0,0,.03); }
.section-card h2 { font-size:14px; font-weight:600; margin:0 0 12px; color:#1f2937; }
.empty { color:#9ca3af; font-size:13px; padding:16px 0; text-align:center; }
.ws-list { display:flex; flex-wrap:wrap; gap:8px; }
.chip { background:#F3F4F6; color:#374151; border:1px solid transparent; padding:6px 12px; border-radius:18px; font-size:13px; cursor:pointer; }
.chip small { color:#9ca3af; margin-left:6px; }
.chip.active { background:#DBEAFE; color:#1E40AF; border-color:#93C5FD; }
.filter-row { display:flex; gap:12px; align-items:center; margin-bottom:12px; }
.btn { padding:6px 14px; border-radius:6px; border:none; cursor:pointer; font-size:13px; }
.btn-primary { background:#2563eb; color:#fff; }
.btn-primary:disabled { opacity:.5; cursor:not-allowed; }
.btn-secondary { background:#f3f4f6; color:#374151; }
.btn-link { background:transparent; border:none; color:#2563eb; cursor:pointer; font-size:12px; margin-right:8px; }
.btn-link.danger { color:#DC2626; }
.form-grid { display:grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap:12px; }
.form-group label { display:block; font-size:12px; color:#6b7280; margin-bottom:4px; }
.form-group.full { grid-column: 1 / -1; }
.form-input, .form-select { padding:6px 10px; border:1px solid #e5e7eb; border-radius:6px; font-size:13px; box-sizing:border-box; }
.form-input { width:100%; }
.actions { display:flex; gap:8px; justify-content:flex-end; margin:12px 0; }
.tbl { width:100%; border-collapse:collapse; font-size:13px; }
.tbl th, .tbl td { padding:8px 10px; text-align:left; border-bottom:1px solid #f3f4f6; }
.tbl th { color:#6b7280; font-weight:500; background:#f9fafb; }
.tbl code { background:#f3f4f6; padding:0 4px; border-radius:3px; font-size:11px; }
.tbl td.completed { color:#16A34A; }
.tbl td.unsupported { color:#D97706; }
.tbl td.failed { color:#DC2626; }
.msg { margin-top:8px; font-size:13px; padding:6px 10px; border-radius:4px; }
.msg.ok { background:#DCFCE7; color:#166534; }
.msg.err { background:#FEE2E2; color:#B91C1C; }
</style>
