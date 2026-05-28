<template>
  <div class="dd-page">
    <div class="dd-toolbar">
      <el-button @click="$router.push('/dashboards')" :icon="ArrowLeft">返回</el-button>
      <span class="dd-title">{{ dashboard?.name }}</span>
      <el-button type="primary" @click="openAddWidget"><el-icon><Plus /></el-icon> 添加图表</el-button>
    </div>

    <div v-if="loading" v-loading="loading" style="min-height:200px" />

    <div v-else-if="widgets.length === 0" class="dd-empty">
      <el-empty description="暂无图表，点击上方「添加图表」创建" />
    </div>

    <div v-else class="dd-grid">
      <ChartWidget
        v-for="w in widgets"
        :key="w.id"
        :widget="w"
        @edit="openEditWidget"
        @delete="handleDeleteWidget"
      />
    </div>

    <WidgetFormDialog v-model="widgetVisible" :mode="widgetMode" :initial-data="selectedWidget" @submit="onWidgetSubmit" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Plus } from '@element-plus/icons-vue'
import { analyticsService } from '@/services'
import ChartWidget from '@/components/analytics/ChartWidget.vue'
import WidgetFormDialog from '@/components/analytics/WidgetFormDialog.vue'

const route = useRoute()
const dashboard = ref(null)
const widgets = ref([])
const loading = ref(false)
const widgetVisible = ref(false)
const widgetMode = ref('create')
const selectedWidget = ref(null)

async function fetchDetail() {
  loading.value = true
  try {
    const res = await analyticsService.getDashboard(parseInt(route.params.id))
    dashboard.value = res
    widgets.value = res.widgets || []
  } catch { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

function openAddWidget() { widgetMode.value = 'create'; selectedWidget.value = null; widgetVisible.value = true }
function openEditWidget(w) { widgetMode.value = 'edit'; selectedWidget.value = { ...w }; widgetVisible.value = true }

async function onWidgetSubmit(data) {
  if (widgetMode.value === 'create') {
    await analyticsService.createWidget(dashboard.value.id, data); ElMessage.success('图表已添加')
  } else {
    await analyticsService.updateWidget(selectedWidget.value.id, data); ElMessage.success('图表已更新')
  }
  fetchDetail()
}

async function handleDeleteWidget(w) {
  try {
    await ElMessageBox.confirm(`确定删除「${w.title}」？`, '删除确认', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' })
    await analyticsService.deleteWidget(w.id); ElMessage.success('已删除'); fetchDetail()
  } catch (e) { if (e !== 'cancel') {} }
}

onMounted(() => fetchDetail())
</script>

<style scoped>
.dd-page{display:flex;flex-direction:column;gap:16px}
.dd-toolbar{display:flex;align-items:center;gap:16px;padding:10px 16px;background:#FFF;border-bottom:1px solid #E5E7EB}
.dd-title{font-weight:600;font-size:15px;color:#1F2937;flex:1}
.dd-empty{padding:60px 0}
.dd-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;padding:0 16px 16px}
@media(max-width:768px){.dd-grid{grid-template-columns:1fr}}
</style>
