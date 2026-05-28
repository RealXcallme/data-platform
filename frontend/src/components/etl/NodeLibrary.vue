<template>
  <div class="nl-panel">
    <h4 class="nl-title">节点库</h4>
    <div class="nl-items">
      <div
        v-for="(info, type) in NODE_TYPES"
        :key="type"
        class="nl-item"
        :style="{ '--nl-color': info.color }"
        draggable="true"
        @dragstart="onDragStart($event, type)"
      >
        <span class="nl-dot" :style="{ background: info.color }"></span>
        <span class="nl-label">{{ info.label }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { NODE_TYPES } from '@/constants/etl'

function onDragStart(event, type) {
  event.dataTransfer.setData('application/vueflow', type)
  event.dataTransfer.effectAllowed = 'move'
}
</script>

<style scoped>
.nl-panel {
  width: 160px; background: #FFF; border-right: 1px solid #E5E7EB;
  padding: 12px; overflow-y: auto; flex-shrink: 0;
}

.nl-title {
  font-size: 13px; font-weight: 600; color: #6B7280;
  margin: 0 0 12px 0; text-transform: uppercase; letter-spacing: 0.5px;
}

.nl-items { display: flex; flex-direction: column; gap: 6px; }

.nl-item {
  display: flex; align-items: center; gap: 8px; padding: 8px 10px;
  border: 1px solid #E5E7EB; border-radius: 6px; cursor: grab;
  font-size: 13px; color: #374151; transition: all 0.15s;
}

.nl-item:hover {
  border-color: var(--nl-color); background: #F9FAFB;
}

.nl-item:active { cursor: grabbing; }

.nl-dot {
  width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0;
}

.nl-label { white-space: nowrap; }
</style>
