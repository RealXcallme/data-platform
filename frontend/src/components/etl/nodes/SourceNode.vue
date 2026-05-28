<template>
  <div class="etl-node" :class="{ error: data.error }" :style="runStyle">
    <Handle type="target" :position="Position.Left" v-if="false" />
    <div class="node-header" :style="{ background: color }">
      <span class="node-type">{{ data.label || '数据源' }}</span>
    </div>
    <div class="node-body">
      <div class="node-field" v-if="data.table_name">📋 {{ data.table_name }}</div>
      <div class="node-field hint" v-else>选择源表...</div>
    </div>
    <Handle type="source" :position="Position.Right" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Handle, Position } from '@vue-flow/core'
import { RUN_STATUS_STYLES } from '@/constants/etl'

const props = defineProps({ data: { type: Object, default: () => ({}) } })
const color = '#3B82F6'
const runStyle = computed(() => {
  const s = RUN_STATUS_STYLES[props.data?.run_status]
  return s ? { borderColor: s.color, borderWidth: '3px' } : {}
})
</script>

<style scoped>
.etl-node { background: #FFF; border-radius: 8px; border: 2px solid #E5E7EB; min-width: 150px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); transition: border-color 0.2s; }
.etl-node.error { border-color: #EF4444; }
.node-header { padding: 6px 12px; border-radius: 6px 6px 0 0; color: #FFF; font-size: 12px; font-weight: 600; }
.node-body { padding: 8px 12px; }
.node-field { font-size: 12px; color: #374151; }
.node-field.hint { color: #9CA3AF; font-style: italic; }
</style>
