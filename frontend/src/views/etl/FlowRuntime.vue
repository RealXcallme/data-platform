<template>
  <div class="fr-page">
    <RuntimeToolbar
      :run-id="runId"
      :can-replay="hasPermission(PERMISSIONS.ETL_RUN)"
      :last-refreshed="lastRefreshed"
      @back="goDesigner"
      @replay="handleReplay"
      @refresh="() => loadRun().then(startPolling)"
    />

    <RuntimeSummaryCards v-if="run" :run="run" />

    <div class="fr-body">
      <FlowCanvas
        readonly
        :nodes="graphNodes"
        :edges="graphEdges"
      />

      <RuntimeTimeline :node-runs="nodeRuns" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { runService } from '@/services'
import { PERMISSIONS } from '@/constants/permissions'
import { useAuthStore } from '@/stores/auth'
import FlowCanvas from '@/components/etl/FlowCanvas.vue'
import RuntimeToolbar from '@/components/etl/RuntimeToolbar.vue'
import RuntimeSummaryCards from '@/components/etl/RuntimeSummaryCards.vue'
import RuntimeTimeline from '@/components/etl/RuntimeTimeline.vue'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const { hasPermission } = auth

const runId = ref(0)
const run = ref(null)
const nodeRuns = ref([])
const graphNodes = ref([])
const graphEdges = ref([])
const lastRefreshed = ref('')
let pollTimer = null

async function loadRun() {
  const id = route.params.id
  if (!id) { ElMessage.error('运行 ID 无效'); router.push('/etl-flows'); return }
  runId.value = parseInt(id)
  try {
    const [detail, graph] = await Promise.all([
      runService.get(runId.value),
      runService.getGraph(runId.value),
    ])
    run.value = detail
    nodeRuns.value = detail.node_runs || []
    graphNodes.value = (graph.nodes || []).map(n => ({
      ...n,
      data: { ...(n.data || {}), run_status: n.run_status },
    }))
    graphEdges.value = graph.edges || []
  } catch {
    ElMessage.error('加载运行记录失败')
    router.push('/etl-flows')
  }
}

async function handleReplay() {
  if (!run.value?.flow_id) return
  try {
    const res = await runService.execute(run.value.flow_id)
    router.push(`/etl-runs/${res.id || res.run_id}`)
  } catch { /* handled */ }
}

function startPolling() {
  stopPolling()
  pollTimer = setInterval(async () => {
    if (!runId.value) return
    try {
      const detail = await runService.get(runId.value)
      run.value = detail
      nodeRuns.value = detail.node_runs || []
      lastRefreshed.value = new Date().toLocaleTimeString('zh-CN')
      // 终态停止轮询
      if (['success', 'failed', 'cancelled'].includes(detail.status)) {
        stopPolling()
        // 加载 graph
        try {
          const graph = await runService.getGraph(runId.value)
          graphNodes.value = (graph.nodes || []).map(n => ({ ...n, data: { ...(n.data || {}), run_status: n.run_status } }))
          graphEdges.value = graph.edges || []
        } catch {}
      }
    } catch { stopPolling() }
  }, 2000)
}

function stopPolling() {
  if (pollTimer) { clearInterval(pollTimer); pollTimer = null }
}

function goDesigner() {
  if (run.value?.flow_id) {
    router.push(`/etl-flows/${run.value.flow_id}/design`)
  } else {
    router.push('/etl-flows')
  }
}

onMounted(() => loadRun().then(startPolling))
onUnmounted(() => stopPolling())
</script>

<style scoped>
.fr-page { display: flex; flex-direction: column; height: calc(100vh - 64px - 48px); }
.fr-body { display: flex; flex: 1; min-height: 0; }
</style>
