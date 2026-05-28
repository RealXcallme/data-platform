<template>
  <div class="page-container">
    <div class="page-header">
      <div class="page-header-text">
        <h1>字段血缘与影响分析</h1>
        <p>基于 ETL 流程画布推导字段级来源/去向；支持选择具体流程进行筛选。</p>
      </div>
      <el-button :loading="loading" @click="loadAll">刷新</el-button>
    </div>

    <div v-if="loadError" class="error-banner">{{ loadError }}</div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">元数据扫描</span>
      </template>
      <div v-if="metaScanLoading" class="empty">扫描中…</div>
      <div v-else-if="metaScanError" class="error-banner">{{ metaScanError }}</div>
      <div v-else-if="metaScanResult" class="meta-scan-grid">
        <div class="ov-card">
          <label>{{ metaScanResult.total_tables ?? '-' }}</label>
          <span>总表数</span>
        </div>
        <div class="ov-card">
          <label>{{ metaScanResult.total_columns ?? '-' }}</label>
          <span>总列数</span>
        </div>
        <div class="ov-card">
          <label>{{ metaScanResult.scanned_tables ?? '-' }}</label>
          <span>已扫描表</span>
        </div>
        <div class="ov-card">
          <label>{{ metaScanResult.lineage_count ?? '-' }}</label>
          <span>血缘关系数</span>
        </div>
        <el-button link type="primary" size="small" @click="loadMetaScan">重新扫描</el-button>
      </div>
      <div v-else class="empty">暂无元数据扫描结果</div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">筛选</span>
      </template>
      <div class="filter-row">
        <span class="filter-label">ETL 流程：</span>
        <el-select v-model="selectedFlowId" placeholder="全部" size="small" class="filter-select" @change="loadLineage">
          <el-option label="全部" value="" />
          <el-option v-for="f in flows" :key="f.id" :label="`#${f.id} ${f.name}`" :value="f.id" />
        </el-select>
        <el-button size="small" :disabled="!nodes.length" @click="exportJSON">导出 JSON</el-button>
        <el-button size="small" disabled title="V1.0 暂未支持 PNG 导出">导出 PNG</el-button>
        <el-button size="small" type="primary" @click="openPerformancePanel">性能分析</el-button>
        <el-button size="small" type="success" @click="showQueryPlanInput = true">查询计划</el-button>
      </div>
    </el-card>

    <el-card v-if="perfPanelVisible" shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">性能分析</span>
          <el-button link size="small" @click="perfPanelVisible = false">✕ 关闭</el-button>
        </div>
      </template>
      <div v-if="perfLoading" class="empty">分析中…</div>
      <div v-else-if="perfError" class="error-banner">{{ perfError }}</div>
      <div v-else-if="perfResult" class="perf-grid">
        <div class="ov-card">
          <label>{{ perfResult.avg_duration_ms ?? '-' }} ms</label>
          <span>平均耗时</span>
        </div>
        <div class="ov-card">
          <label>{{ perfResult.max_duration_ms ?? '-' }} ms</label>
          <span>最大耗时</span>
        </div>
        <div class="ov-card">
          <label>{{ perfResult.rows_processed ?? '-' }}</label>
          <span>处理行数</span>
        </div>
        <div class="ov-card">
          <label>{{ formatPct(perfResult.cpu_usage_pct) }}</label>
          <span>CPU 使用率</span>
        </div>
        <div class="ov-card">
          <label>{{ formatPct(perfResult.memory_usage_pct) }}</label>
          <span>内存使用率</span>
        </div>
        <div class="ov-card">
          <label>{{ perfResult.io_read_bytes ?? '-' }}</label>
          <span>IO 读取 (bytes)</span>
        </div>
      </div>
      <div v-else class="empty">暂无性能数据，请先选择流程后点击"性能分析"</div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">血缘节点 ({{ nodes.length }} 个) / 边 ({{ edges.length }} 条)</span>
      </template>
      <div v-if="!nodes.length && !loading" class="empty">暂无血缘数据，请先创建包含节点的 ETL 流程。</div>
      <div v-else class="lineage-tables">
        <table class="data-table">
          <thead>
            <tr><th>ID</th><th>名称</th><th>类型</th><th>所属流程</th></tr>
          </thead>
          <tbody>
            <tr v-for="n in nodes" :key="n.id">
              <td><code>{{ n.id }}</code></td>
              <td>{{ n.name }}</td>
              <td>{{ n.type }}</td>
              <td>#{{ n.flow_id }}</td>
            </tr>
          </tbody>
        </table>
        <table class="data-table">
          <thead>
            <tr><th>来源</th><th>→</th><th>去向</th><th>类型</th></tr>
          </thead>
          <tbody>
            <tr v-for="(e, i) in edges" :key="i">
              <td><code>{{ e.source }}</code></td>
              <td>→</td>
              <td><code>{{ e.target }}</code></td>
              <td>{{ e.type }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">最近运行（参考影响范围）</span>
      </template>
      <div v-if="!recent.length && !loading" class="empty">暂无最近运行记录</div>
      <table v-else class="data-table">
        <thead>
          <tr><th>类型</th><th>ID</th><th>关联</th><th>状态</th><th>时间</th></tr>
        </thead>
        <tbody>
          <tr v-for="r in recent" :key="r.type + '-' + r.id">
            <td>{{ r.type }}</td>
            <td>#{{ r.id }}</td>
            <td>{{ r.flow_id ? `flow #${r.flow_id}` : (r.name || '-') }}</td>
            <td><span :class="['status-tag', r.status]">{{ r.status }}</span></td>
            <td>{{ r.created_at || r.last_run_at || r.updated_at }}</td>
          </tr>
        </tbody>
      </table>
    </el-card>

    <div v-if="showQueryPlanInput" class="mask" @click.self="showQueryPlanInput = false">
      <div class="query-plan-drawer">
        <div class="query-plan-drawer-header">
          <h2>查询计划</h2>
          <el-button link size="small" @click="closeQueryPlan">✕ 关闭</el-button>
        </div>
        <div class="query-plan-body">
          <div class="filter-row">
            <span class="filter-label">查询 ID：</span>
            <el-input v-model="queryPlanId" placeholder="请输入查询 ID" size="small" class="filter-input" @keyup.enter="loadQueryPlan" />
            <el-button type="primary" size="small" :loading="qpLoading" :disabled="!queryPlanId" @click="loadQueryPlan">
              查询
            </el-button>
          </div>
          <div v-if="qpError" class="error-banner">{{ qpError }}</div>
          <div v-if="qpResult" class="qp-result">
            <h3>执行计划</h3>
            <pre class="result-pre">{{ formatQueryPlan(qpResult) }}</pre>
          </div>
          <div v-if="!qpResult && !qpLoading && !qpError" class="empty">输入查询 ID 后点击"查询"查看执行计划</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { analysisService, etlService } from '@/services'

const flows = ref([])
const selectedFlowId = ref('')
const nodes = ref([])
const edges = ref([])
const recent = ref([])
const loading = ref(false)
const loadError = ref('')

const metaScanResult = ref(null)
const metaScanLoading = ref(false)
const metaScanError = ref('')

const perfPanelVisible = ref(false)
const perfResult = ref(null)
const perfLoading = ref(false)
const perfError = ref('')

const showQueryPlanInput = ref(false)
const queryPlanId = ref('')
const qpResult = ref(null)
const qpLoading = ref(false)
const qpError = ref('')

async function loadMetaScan() {
  metaScanLoading.value = true; metaScanError.value = ''
  try {
    const data = await analysisService.metadataScan()
    metaScanResult.value = data
  } catch (e) {
    metaScanResult.value = null
    metaScanError.value = e?.message || '元数据扫描失败'
  } finally { metaScanLoading.value = false }
}

async function openPerformancePanel() {
  perfPanelVisible.value = true
  perfError.value = ''
  perfResult.value = null
  perfLoading.value = true
  try {
    const payload = {
      flow_id: selectedFlowId.value || null,
      node_count: nodes.value.length,
      edge_count: edges.value.length,
    }
    const data = await analysisService.performance(payload)
    perfResult.value = data
  } catch (e) {
    perfResult.value = null
    perfError.value = e?.message || '性能分析失败'
  } finally { perfLoading.value = false }
}

async function loadQueryPlan() {
  if (!queryPlanId.value.trim()) return
  qpLoading.value = true; qpError.value = ''
  try {
    const data = await analysisService.queryPlan(queryPlanId.value.trim())
    qpResult.value = data
  } catch (e) {
    qpResult.value = null
    qpError.value = e?.message || '查询计划获取失败'
  } finally { qpLoading.value = false }
}

function closeQueryPlan() {
  showQueryPlanInput.value = false
  queryPlanId.value = ''
  qpResult.value = null
  qpError.value = ''
}

function formatPct(val) {
  if (val === null || val === undefined) return '-'
  return `${Number(val).toFixed(1)}%`
}

function formatQueryPlan(data) {
  if (!data) return '暂无数据'
  try {
    return JSON.stringify(data, null, 2)
  } catch {
    return String(data)
  }
}

async function loadFlows() {
  try {
    const r = await etlService.list({ page: 1, page_size: 100 })
    flows.value = r?.items || []
  } catch (_) { flows.value = [] }
}

async function loadLineage() {
  loading.value = true; loadError.value = ''
  try {
    const params = selectedFlowId.value ? { flow_id: selectedFlowId.value } : {}
    const data = await analysisService.lineageData(params)
    nodes.value = data?.nodes || []
    edges.value = data?.edges || []
  } catch (e) {
    nodes.value = []; edges.value = []
    loadError.value = e?.message || '加载血缘失败'
  } finally { loading.value = false }
}

async function loadRecent() {
  try {
    const data = await analysisService.recentActivity({ limit: 10 })
    recent.value = [...(data?.etl_runs || []), ...(data?.sync_tasks || [])]
  } catch (_) { recent.value = [] }
}

async function loadAll() {
  await Promise.allSettled([loadFlows(), loadLineage(), loadRecent(), loadMetaScan()])
}

function exportJSON() {
  const payload = JSON.stringify({ flow_id: selectedFlowId.value || null, nodes: nodes.value, edges: edges.value }, null, 2)
  const blob = new Blob([payload], { type: 'application/json' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `lineage_${selectedFlowId.value || 'all'}_${Date.now()}.json`
  a.click()
  URL.revokeObjectURL(a.href)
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

.filter-row {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.filter-label {
  font-size: 13px;
  color: #6b7280;
}

.filter-select {
  width: 240px;
}

.filter-input {
  width: 240px;
}

.empty {
  color: #9ca3af;
  font-size: 13px;
  padding: 16px 0;
  text-align: center;
}

.meta-scan-grid {
  display: flex;
  align-items: center;
  gap: 20px;
  flex-wrap: wrap;
}

.ov-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  background: #f9fafb;
  border: 1px solid #f3f4f6;
  border-radius: 8px;
  padding: 12px 18px;
  min-width: 100px;
}

.ov-card label {
  font-size: 22px;
  font-weight: 700;
  color: #1f2937;
  cursor: inherit;
}

.ov-card span {
  font-size: 12px;
  color: #6b7280;
}

.perf-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

@media (max-width: 700px) {
  .perf-grid {
    grid-template-columns: repeat(2, 1fr);
  }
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

.status-tag.success {
  background: #dcfce7;
  color: #166534;
}

.status-tag.failed {
  background: #fee2e2;
  color: #b91c1c;
}

.status-tag.running,
.status-tag.pending {
  background: #dbeafe;
  color: #1e40af;
}

.lineage-tables {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 16px;
}

@media (max-width: 900px) {
  .lineage-tables {
    grid-template-columns: 1fr;
  }
}

.mask {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.35);
  z-index: 100;
  display: flex;
  justify-content: flex-end;
}

.query-plan-drawer {
  width: 520px;
  max-width: 90vw;
  height: 100%;
  background: #fff;
  display: flex;
  flex-direction: column;
  box-shadow: -4px 0 12px rgba(0, 0, 0, 0.1);
}

.query-plan-drawer-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid #e5e7eb;
}

.query-plan-drawer-header h2 {
  font-size: 16px;
  font-weight: 600;
  margin: 0;
  color: #1f2937;
}

.query-plan-body {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.qp-result {
  margin-top: 12px;
}

.qp-result h3 {
  font-size: 14px;
  font-weight: 600;
  margin: 0 0 8px;
  color: #1f2937;
}

.result-pre {
  background: #1e293b;
  color: #e2e8f0;
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 12px;
  line-height: 1.6;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-all;
  max-height: 60vh;
  overflow-y: auto;
}
</style>
