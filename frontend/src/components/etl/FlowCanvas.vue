<template>
  <div class="fc-root">
    <NodeLibrary v-if="!readonly" />

    <div class="fc-canvas-wrap" @drop="onDrop" @dragover.prevent>
      <VueFlow
        :nodes="nodes"
        :edges="edges"
        :node-types="nodeTypeMap"
        :default-edge-options="edgeDefaults"
        :nodes-draggable="!readonly"
        :nodes-connectable="!readonly"
        :elements-selectable="!readonly"
        fit-view-on-init
        @connect="readonly ? undefined : onConnect"
        @node-click="readonly ? undefined : onNodeClick"
        @pane-click="readonly ? undefined : onPaneClick"
      >
        <Background />
        <Controls v-if="!readonly" />
      </VueFlow>
    </div>

    <NodeConfigPanel
      v-if="!readonly && selectedNode"
      :node="selectedNode"
      @update:data="(payload) => emit('update-node-data', selectedNode.id, payload)"
      @delete="emit('remove-node', selectedNode.id)"
    />
  </div>
</template>

<script setup>
import { ElMessage } from 'element-plus'
import { VueFlow, useVueFlow } from '@vue-flow/core'
import { Background } from '@vue-flow/background'
import { Controls } from '@vue-flow/controls'
import '@vue-flow/core/dist/style.css'
import '@vue-flow/core/dist/theme-default.css'
import { nodeTypeMap, NODE_SCHEMAS } from '@/constants/etl'
import NodeLibrary from './NodeLibrary.vue'
import NodeConfigPanel from './NodeConfigPanel.vue'

const props = defineProps({
  nodes: { type: Array, default: () => [] },
  edges: { type: Array, default: () => [] },
  selectedNode: { type: Object, default: null },
  readonly: { type: Boolean, default: false },
})

const emit = defineEmits([
  'update:nodes', 'update:edges',
  'add-node', 'connect', 'select-node', 'clear-selection',
  'update-node-data', 'remove-node',
])

const edgeDefaults = { type: 'smoothstep', animated: false }

const { screenToFlowCoordinate } = useVueFlow()

function onDrop(event) {
  if (props.readonly) return
  const type = event.dataTransfer.getData('application/vueflow')
  if (!type || !NODE_SCHEMAS[type]) return
  const position = screenToFlowCoordinate({ x: event.clientX, y: event.clientY })
  emit('add-node', type, position)
}

function onConnect(connection) {
  emit('connect', connection.source, connection.target)
}

function onNodeClick({ node }) {
  emit('select-node', node.id)
}

function onPaneClick() {
  emit('clear-selection')
}
</script>

<style scoped>
.fc-root { display: flex; flex: 1; min-height: 0; }
.fc-canvas-wrap { flex: 1; position: relative; }
</style>
