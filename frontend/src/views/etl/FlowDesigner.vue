<template>
  <div class="fd-page">
    <div class="fd-toolbar">
      <el-button @click="goBack" :icon="ArrowLeft">返回</el-button>
      <span class="fd-title">{{ designer.flowName.value }}</span>
      <div class="fd-toolbar-right">
        <SaveIndicator :save-state="saveState" v-if="!isReadonly" />
        <el-button @click="handleValidate" :loading="validating" v-if="!isReadonly">校验</el-button>
        <el-button type="success" @click="handleRun" :loading="running" v-if="hasPermission(PERMISSIONS.ETL_RUN)">运行</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving" v-if="!isReadonly">保存</el-button>
      </div>
    </div>

    <div v-if="isReadonly" class="fd-readonly-bar">
      <el-icon><Warning /></el-icon> 当前为只读模式，无法编辑
    </div>

    <FlowCanvas
      :nodes="designer.nodes.value"
      :edges="designer.edges.value"
      :selected-node="designer.selectedNode.value"
      :readonly="isReadonly"
      @add-node="onAddNode"
      @connect="onConnect"
      @select-node="onSelectNode"
      @clear-selection="onClearSelection"
      @update-node-data="onUpdateNodeData"
      @remove-node="onRemoveNode"
    />
  </div>
</template>

<script setup>
import { ref, watch, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Warning } from '@element-plus/icons-vue'
import { PERMISSIONS } from '@/constants/permissions'
import { useAuthStore } from '@/stores/auth'
import { useFlowDesigner } from '@/composables/useFlowDesigner'
import { useAutoSave } from '@/composables/useAutoSave'
import { useDirtyGuard } from '@/composables/useDirtyGuard'
import { backupToLocal, checkLocalBackup, clearLocalBackupIfServerNewer } from '@/composables/useLocalBackup'
import { runService } from '@/services'
import FlowCanvas from '@/components/etl/FlowCanvas.vue'
import SaveIndicator from '@/components/etl/SaveIndicator.vue'

const router = useRouter()
const route = useRoute()
const flowId = parseInt(route.params.id)

const designer = useFlowDesigner(flowId)
const saving = ref(false)
const validating = ref(false)
const running = ref(false)
const serverUpdatedAt = ref(null)

const isValidFlow = computed(() => Number.isFinite(flowId))

const auth = useAuthStore()
const { hasPermission } = auth
const isReadonly = computed(() => !isValidFlow.value || !hasPermission(PERMISSIONS.ETL_EDIT))

// 自动保存（readonly 时停用）
const autoSaveResult = isReadonly.value
  ? null
  : useAutoSave(() => designer.saveFlow(), [designer.nodes, designer.edges], { debounceMs: 1000 })
const saveState = computed(() => autoSaveResult?.saveState?.value || 'idle')
const isDirty = computed(() => autoSaveResult?.isDirty?.value || false)
const markClean = () => autoSaveResult?.markClean?.()

// 离开保护
useDirtyGuard(isDirty, {
  confirmMessage: '有未保存的修改，确定离开吗？'
})

// 每次 isDirty 变化时存草稿到本地
watch(isDirty, (dirty) => {
  if (dirty) {
    backupToLocal(flowId, {
      flowName: designer.flowName.value,
      selectedNodeId: designer.selectedNodeId.value,
      nodes: designer.nodes.value,
      edges: designer.edges.value,
    })
  }
})

// 保存成功后清除本地草稿（服务端已是最新）
watch(saveState, (state) => {
  if (state === 'saved') {
    clearLocalBackupIfServerNewer(flowId, Date.now())
  }
})

// 事件 → composable
function onAddNode(type, position) { designer.addNode(type, position) }
function onSelectNode(nodeId) { designer.selectNode(nodeId) }
function onClearSelection() { designer.clearSelection() }
function onUpdateNodeData(nodeId, payload) { designer.updateNodeData(nodeId, payload) }
function onRemoveNode(nodeId) { designer.removeNode(nodeId) }

function onConnect(sourceId, targetId) {
  const result = designer.connectEdge(sourceId, targetId)
  if (!result.valid) ElMessage.warning(result.message)
}

async function handleRun() {
  running.value = true
  try {
    await designer.saveFlow()  // 先保存
    const res = await runService.execute(flowId)
    const runId = res.id || res.run_id
    if (runId) {
      router.push(`/etl-runs/${runId}`)
      ElMessage.success('执行完成')
    }
  } catch { /* handled by interceptor */ }
  finally { running.value = false }
}

async function handleSave() {
  saving.value = true
  try {
    await designer.saveFlow()
    clearLocalBackupIfServerNewer(flowId, Date.now())
    ElMessage.success('保存成功')
  } catch { /* handled by interceptor */ }
  finally { saving.value = false }
}

async function handleValidate() {
  validating.value = true
  try {
    const result = designer.validateFlow()
    if (result.valid) {
      ElMessage.success(`校验通过 — ${result.node_count} 个节点, ${result.edge_count} 条连线`)
    } else {
      ElMessage.warning(`校验未通过：${result.issues.map(i => i.message).join('；')}`)
    }
  } finally { validating.value = false }
}

function goBack() { router.push('/etl-flows') }

// ===== 初始化：加载 + 草稿恢复 =====
onMounted(async () => {
  // /flow-designer 菜单项无 :id 参数，flowId=NaN 时跳到列表页让用户先选流程，
  // 避免发起 GET /api/v1/etl-flows/NaN/ 触发 404。
  if (!isValidFlow.value) {
    ElMessage.info('请先在列表中选择要设计的流程')
    router.replace('/etl-flows')
    return
  }
  try {
    await designer.loadFlow()
    serverUpdatedAt.value = new Date().toISOString()

    // 检查本地草稿
    const { hasBackup, chooseServer, backup } = await checkLocalBackup(flowId, serverUpdatedAt.value)
    if (hasBackup && !chooseServer && backup) {
      // 恢复草稿
      designer.nodes.value = backup.nodes || []
      designer.edges.value = backup.edges || []
      if (backup.flowName) designer.flowName.value = backup.flowName
      if (backup.selectedNodeId) designer.selectNode(backup.selectedNodeId)
      markClean()
      ElMessage.success('已恢复本地草稿')
    }
  } catch {
    ElMessage.error('加载流程失败')
    router.push('/etl-flows')
  }
})
</script>

<style scoped>
.fd-page { display: flex; flex-direction: column; height: calc(100vh - 64px - 48px); }

.fd-toolbar {
  display: flex; align-items: center; gap: 16px;
  padding: 10px 16px; background: #FFF; border-bottom: 1px solid #E5E7EB; flex-shrink: 0;
}

.fd-title { font-weight: 600; font-size: 15px; color: #1F2937; }

.fd-toolbar-right { margin-left: auto; display: flex; gap: 8px; align-items: center; }

.fd-readonly-bar {
  display: flex; align-items: center; gap: 8px; padding: 6px 16px;
  background: #FFFBEB; color: #92400E; font-size: 13px; border-bottom: 1px solid #FDE68A;
}
</style>
