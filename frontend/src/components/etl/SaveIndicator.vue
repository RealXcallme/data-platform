<template>
  <div class="si-root" :class="saveState">
    <span class="si-dot"></span>
    <span class="si-text">{{ text }}</span>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  saveState: { type: String, default: 'idle' }
})

const text = computed(() => {
  const map = {
    idle: '已保存',
    unsaved: '未保存',
    saving: '保存中...',
    saved: '已保存',
    error: '保存失败',
  }
  return map[props.saveState] || ''
})
</script>

<style scoped>
.si-root {
  display: flex; align-items: center; gap: 5px; font-size: 12px;
  padding: 2px 10px; border-radius: 4px;
}

.si-dot {
  width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0;
}

/* idle / saved */
.si-root.idle   .si-dot { background: #9CA3AF; }
.si-root.saved  .si-dot { background: #22C55E; }
.si-root.idle   { color: #6B7280; }
.si-root.saved  { color: #16A34A; }

/* unsaved */
.si-root.unsaved .si-dot { background: #F59E0B; }
.si-root.unsaved { color: #D97706; }

/* saving */
.si-root.saving .si-dot { background: #3B82F6; animation: pulse 1s infinite; }
.si-root.saving { color: #2563EB; }

/* error */
.si-root.error .si-dot { background: #EF4444; }
.si-root.error { color: #DC2626; }

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}
</style>
