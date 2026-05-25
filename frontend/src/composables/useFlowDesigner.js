import { ref, computed } from 'vue'
import { etlService } from '@/services'
import { NODE_SCHEMAS, validateConnection } from '@/constants/etl'

export function useFlowDesigner(flowId) {
  // ===== 状态 =====
  const nodes = ref([])
  const edges = ref([])
  const selectedNodeId = ref(null)
  const flowName = ref('')
  const flowStatus = ref('draft')

  const selectedNode = computed(() =>
    nodes.value.find(n => n.id === selectedNodeId.value) || null
  )

  // ===== 节点操作 =====
  function addNode(type, position) {
    const schema = NODE_SCHEMAS[type]
    if (!schema) return null
    const node = {
      id: `${type}_${Date.now()}`,
      type,
      position: { x: position.x, y: position.y },
      data: { ...schema.defaultData },
    }
    nodes.value.push(node)
    return node
  }

  function updateNodeData(nodeId, payload) {
    const node = nodes.value.find(n => n.id === nodeId)
    if (!node) return
    node.data = { ...node.data, ...payload }
  }

  function removeNode(nodeId) {
    nodes.value = nodes.value.filter(n => n.id !== nodeId)
    edges.value = edges.value.filter(e => e.source !== nodeId && e.target !== nodeId)
    if (selectedNodeId.value === nodeId) selectedNodeId.value = null
  }

  function selectNode(nodeId) { selectedNodeId.value = nodeId }
  function clearSelection() { selectedNodeId.value = null }

  // ===== 连线操作 =====
  function connectEdge(sourceId, targetId) {
    const src = nodes.value.find(n => n.id === sourceId)
    const tgt = nodes.value.find(n => n.id === targetId)
    if (!src || !tgt) return { valid: false, message: '节点不存在' }

    const result = validateConnection(src, tgt, edges.value)
    if (!result.valid) return result

    edges.value.push({
      id: `e_${sourceId}_${targetId}`,
      source: sourceId,
      target: targetId,
      type: 'smoothstep',
    })
    return { valid: true }
  }

  // ===== 持久化 =====
  async function loadFlow() {
    const flow = await etlService.get(flowId)
    flowName.value = flow.name
    flowStatus.value = flow.status
    const canvas = flow.canvas_json || {}
    nodes.value = (canvas.nodes || []).map(n => ({
      ...n,
      data: { ...(NODE_SCHEMAS[n.type]?.defaultData || {}), ...(n.data || {}) },
    }))
    edges.value = (canvas.edges || []).map(e => ({ ...e }))
  }

  async function saveFlow() {
    await etlService.update(flowId, {
      canvas_json: { nodes: nodes.value, edges: edges.value },
    })
  }

  function validateFlow() {
    const allNodes = nodes.value
    const allEdges = edges.value
    const issues = []

    // 清除旧 error
    allNodes.forEach(n => { if (n.data) n.data.error = false })

    if (allNodes.length === 0) {
      issues.push({ type: 'empty', message: '画布上没有节点' })
    } else {
      const ids = allNodes.map(n => n.id)
      if (new Set(ids).size !== ids.length) {
        issues.push({ type: 'duplicate_id', message: '节点 ID 重复' })
      }
      const hasSource = allNodes.some(n => n.type === 'source')
      const hasSink = allNodes.some(n => n.type === 'sink')
      if (!hasSource || !hasSink) {
        issues.push({ type: 'missing_required', message: '至少需要 Source 和 Sink 节点' })
        if (!hasSource) allNodes.forEach(n => { if (n.data) n.data.error = true })
      }

      const idSet = new Set(ids)
      for (const e of allEdges) {
        if (!idSet.has(e.source)) issues.push({ type: 'invalid_edge', edge_id: e.id, message: `source "${e.source}" 不存在` })
        if (!idSet.has(e.target)) issues.push({ type: 'invalid_edge', edge_id: e.id, message: `target "${e.target}" 不存在` })
        if (e.source === e.target) issues.push({ type: 'self_loop', edge_id: e.id, message: '不允许自连接' })
      }

      // 高亮问题边关联的节点
      if (issues.length > 0) {
        for (const iss of issues) {
          if (iss.edge_id) {
            const e = allEdges.find(ed => ed.id === iss.edge_id)
            if (e) {
              const src = allNodes.find(n => n.id === e.source)
              const tgt = allNodes.find(n => n.id === e.target)
              if (src?.data) src.data.error = true
              if (tgt?.data) tgt.data.error = true
            }
          }
        }
      }
    }

    return { valid: issues.length === 0, node_count: allNodes.length, edge_count: allEdges.length, issues }
  }

  return {
    nodes, edges, selectedNode, selectedNodeId,
    flowName, flowStatus,
    addNode, updateNodeData, removeNode, selectNode, clearSelection,
    connectEdge,
    loadFlow, saveFlow, validateFlow,
  }
}
