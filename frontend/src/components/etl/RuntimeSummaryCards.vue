<template>
  <div class="rsc-root">
    <div class="rsc-card"><span class="rsc-val">{{ run.total_nodes }}</span><span class="rsc-label">总节点</span></div>
    <div class="rsc-card success"><span class="rsc-val">{{ run.success_nodes }}</span><span class="rsc-label">成功</span></div>
    <div class="rsc-card danger"><span class="rsc-val">{{ run.failed_nodes }}</span><span class="rsc-label">失败</span></div>
    <div class="rsc-card warning"><span class="rsc-val">{{ run.skipped_nodes }}</span><span class="rsc-label">跳过</span></div>
    <div class="rsc-card"><span class="rsc-val">{{ run.duration_seconds }}s</span><span class="rsc-label">耗时</span></div>
    <div class="rsc-card"><el-tag :type="statusTag" size="small">{{ statusLabel }}</el-tag></div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({ run: { type: Object, default: () => ({}) } })

const statusTag = computed(() => {
  const m = { success: 'success', failed: 'danger', running: 'warning', pending: 'info', cancelled: '' }
  return m[props.run.status] || 'info'
})

const statusLabel = computed(() => {
  const m = { success: '执行成功', failed: '执行失败', running: '运行中', pending: '等待中', cancelled: '已取消' }
  return m[props.run.status] || props.run.status
})
</script>

<style scoped>
.rsc-root { display: flex; gap: 12px; flex-wrap: wrap; padding: 12px 16px; background: #FFF; border-bottom: 1px solid #E5E7EB; }
.rsc-card { display: flex; flex-direction: column; align-items: center; padding: 6px 16px; border-radius: 8px; background: #F9FAFB; min-width: 70px; }
.rsc-val { font-size: 20px; font-weight: 700; color: #1F2937; }
.rsc-label { font-size: 11px; color: #6B7280; margin-top: 2px; }
.rsc-card.success .rsc-val { color: #16A34A; }
.rsc-card.danger  .rsc-val { color: #DC2626; }
.rsc-card.warning .rsc-val { color: #D97706; }
</style>
