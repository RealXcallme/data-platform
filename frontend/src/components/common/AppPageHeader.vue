<template>
  <div class="aph-root">
    <div class="aph-left">
      <el-button v-if="back" @click="$router.push(back)" :icon="ArrowLeft" size="small" class="aph-back">返回</el-button>
      <div class="aph-text">
        <h2 class="aph-title">{{ title }}</h2>
        <p class="aph-desc" v-if="description">{{ description }}</p>
      </div>
    </div>
    <div class="aph-actions" v-if="$slots.actions">
      <slot name="actions" />
    </div>
  </div>
</template>

<script setup>
import { ArrowLeft } from '@element-plus/icons-vue'
defineProps({
  title: { type: String, required: true },
  description: { type: String, default: '' },
  back: { type: String, default: '' },
})
</script>

<style scoped>
.aph-root { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 4px; }
.aph-left { display: flex; align-items: flex-start; gap: 8px; }
.aph-back { margin-top: 4px; }
.aph-title { font-size: 18px; font-weight: 600; color: #1F2937; margin: 0; }
.aph-desc { font-size: 13px; color: #6B7280; margin: 4px 0 0 0; }
.aph-actions { display: flex; gap: 8px; flex-shrink: 0; }
</style>
