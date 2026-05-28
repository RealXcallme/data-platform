<template>
  <div class="rtl-panel">
    <h4 class="rtl-title">执行时间线</h4>
    <div class="rtl-list" v-if="nodeRuns.length">
      <div
        v-for="nr in nodeRuns"
        :key="nr.id"
        class="rtl-item"
        :style="{ borderLeftColor: RUN_STATUS_STYLES[nr.status]?.color || '#9CA3AF' }"
      >
        <div class="rtl-header">
          <span class="rtl-order">#{{ nr.execution_order }}</span>
          <span class="rtl-label">{{ nr.node_label }}</span>
          <span class="rtl-type">{{ nr.node_type }}</span>
        </div>
        <div class="rtl-meta">
          <el-tag :type="statusTag(nr.status)" size="small">{{ RUN_STATUS_STYLES[nr.status]?.label || nr.status }}</el-tag>
          <span class="rtl-dur">{{ nr.duration_seconds ? nr.duration_seconds + 's' : '-' }}</span>
          <span class="rtl-rows">入 {{ nr.input_rows?.toLocaleString() }} → 出 {{ nr.output_rows?.toLocaleString() }}</span>
        </div>
        <div v-if="nr.error_message" class="rtl-error">{{ nr.error_message }}</div>
      </div>
    </div>
    <el-empty v-else description="无执行记录" :image-size="60" />
  </div>
</template>

<script setup>
import { RUN_STATUS_STYLES } from '@/constants/etl'

defineProps({
  nodeRuns: { type: Array, default: () => [] }
})

function statusTag(s) {
  const m = { success: 'success', failed: 'danger', skipped: 'warning', running: '', pending: 'info' }
  return m[s] || 'info'
}
</script>

<style scoped>
.rtl-panel { width: 280px; background: #FFF; border-left: 1px solid #E5E7EB; padding: 12px; overflow-y: auto; flex-shrink: 0; }
.rtl-title { font-size: 13px; font-weight: 600; color: #6B7280; margin: 0 0 12px 0; text-transform: uppercase; }
.rtl-list { display: flex; flex-direction: column; gap: 8px; }
.rtl-item { padding: 8px 10px; border-left: 3px solid #E5E7EB; background: #F9FAFB; border-radius: 0 6px 6px 0; }
.rtl-header { display: flex; align-items: center; gap: 6px; margin-bottom: 4px; }
.rtl-order { font-size: 10px; color: #9CA3AF; font-weight: 600; }
.rtl-label { font-size: 13px; font-weight: 500; color: #1F2937; }
.rtl-type { font-size: 11px; color: #9CA3AF; }
.rtl-meta { display: flex; align-items: center; gap: 8px; font-size: 11px; color: #6B7280; }
.rtl-dur { font-weight: 500; }
.rtl-rows { font-size: 10px; }
.rtl-error { font-size: 11px; color: #EF4444; margin-top: 4px; }
</style>
