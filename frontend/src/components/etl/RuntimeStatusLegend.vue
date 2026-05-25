<template>
  <div class="rsl-root">
    <span v-for="(style, key) in RUN_STATUS_STYLES" :key="key" class="rsl-item">
      <span class="rsl-dot" :style="{ background: style.color }"></span>
      {{ style.label }}
    </span>
  </div>
</template>

<script setup>
import { RUN_STATUS_STYLES } from '@/constants/etl'
</script>

<style scoped>
.rsl-root { display: flex; gap: 10px; font-size: 11px; color: #6B7280; }
.rsl-item { display: flex; align-items: center; gap: 3px; }
.rsl-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
</style>
