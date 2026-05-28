<template>
  <el-card class="cw-root" shadow="hover">
    <template #header>
      <div class="cw-header">
        <span class="cw-title">{{ widget.title }}</span>
        <div class="cw-actions">
          <el-button link size="small" @click="$emit('edit', widget)">编辑</el-button>
          <el-button link type="danger" size="small" @click="$emit('delete', widget)">删除</el-button>
        </div>
      </div>
    </template>

    <div v-loading="loading" class="cw-body">
      <div v-if="error" class="cw-error">
        <span>{{ error }}</span>
        <el-button size="small" @click="fetchData">重试</el-button>
      </div>
      <v-chart v-else-if="option" :option="option" autoresize class="cw-chart" />
      <el-empty v-else description="暂无数据" :image-size="60" />
    </div>
  </el-card>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import VChart from 'vue-echarts'
import { analyticsService } from '@/services'

const props = defineProps({ widget: { type: Object, required: true } })
defineEmits(['edit', 'delete'])

const loading = ref(false)
const error = ref(null)
const option = ref(null)

function buildOption(data) {
  const ct = data.chart_type
  if (ct === 'line' || ct === 'bar') {
    return {
      tooltip: { trigger: 'axis' },
      grid: { left: 12, right: 16, top: 8, bottom: 24 },
      xAxis: data.xAxis || { type: 'category', data: [] },
      yAxis: { type: 'value', axisLabel: { fontSize: 11 } },
      series: (data.series || []).map(s => ({ ...s, smooth: ct === 'line' })),
    }
  }
  if (ct === 'pie') {
    return {
      tooltip: { trigger: 'item' },
      series: (data.series || []).map(s => ({
        ...s,
        radius: s.radius || ['40%', '70%'],
        center: ['50%', '55%'],
        label: { show: true, fontSize: 11 },
      })),
    }
  }
  return null
}

async function fetchData() {
  loading.value = true; error.value = null
  try {
    const data = await analyticsService.getWidgetData(props.widget.id)
    option.value = buildOption(data)
  } catch (e) {
    error.value = e?.message || '加载失败'; option.value = null
  } finally { loading.value = false }
}

watch(() => props.widget.id, () => fetchData())
onMounted(() => fetchData())
</script>

<style scoped>
.cw-root { min-height: 280px; }
.cw-header { display: flex; justify-content: space-between; align-items: center; }
.cw-title { font-weight: 500; font-size: 14px; }
.cw-actions { display: flex; gap: 4px; }
.cw-body { height: 320px; display: flex; align-items: center; justify-content: center; }
.cw-error { text-align: center; color: #EF4444; font-size: 13px; display: flex; flex-direction: column; gap: 8px; align-items: center; }
.cw-chart { width: 100%; height: 100%; }
</style>
