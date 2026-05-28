<template>
  <div class="rt-bar">
    <div class="rt-left">
      <el-button @click="$emit('back')" :icon="ArrowLeft">返回设计器</el-button>
      <span class="rt-title">运行详情 #{{ runId }}</span>
    </div>
    <div class="rt-right">
      <RuntimeStatusLegend />
      <el-button @click="$emit('replay')" type="primary" v-if="canReplay">重新运行</el-button>
      <el-button @click="$emit('refresh')">刷新</el-button>
      <span class="rt-refresh" v-if="lastRefreshed">最后刷新 {{ lastRefreshed }}</span>
    </div>
  </div>
</template>

<script setup>
import { ArrowLeft } from '@element-plus/icons-vue'
import RuntimeStatusLegend from './RuntimeStatusLegend.vue'

defineProps({ runId: { type: Number, default: 0 }, canReplay: { type: Boolean, default: true }, lastRefreshed: { type: String, default: '' } })
defineEmits(['back', 'replay', 'refresh'])
</script>

<style scoped>
.rt-bar { display: flex; align-items: center; justify-content: space-between; padding: 10px 16px; background: #FFF; border-bottom: 1px solid #E5E7EB; }
.rt-left { display: flex; align-items: center; gap: 12px; }
.rt-title { font-weight: 600; font-size: 14px; color: #1F2937; }
.rt-right { display: flex; align-items: center; gap: 8px; }
.rt-refresh { font-size: 11px; color: #9CA3AF; }
</style>
