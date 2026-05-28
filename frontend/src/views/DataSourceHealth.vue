<template>
  <div class="page-container">
    <div class="page-header">
      <h1>数据源健康检查</h1>
      <p>查看每个数据源的健康状态、最近检测时间，并支持立即测试连接。</p>
    </div>
    <div class="page-actions">
      <el-button :icon="Refresh" :loading="loading" @click="handleRefresh">
        {{ loading ? '加载中…' : '刷新' }}
      </el-button>
    </div>

    <el-alert v-if="loadError" :title="loadError" type="error" show-icon closable @close="loadError=''" class="error-banner" />

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">数据源 ({{ healthList.length }})</span>
          <span v-if="checkedAt" class="checked-ts">最近检测：{{ checkedAt }}</span>
        </div>
      </template>

      <div v-if="!healthList.length && !loading" class="empty">暂无数据源</div>

      <el-table
        v-else
        v-loading="loading"
        :data="healthList"
        stripe
        size="small"
        style="width: 100%"
      >
        <el-table-column label="ID" width="60">
          <template #default="{ row }">#{{ row.id }}</template>
        </el-table-column>

        <el-table-column prop="name" label="名称" min-width="140" show-overflow-tooltip />

        <el-table-column prop="type" label="类型" width="90" />

        <el-table-column prop="host" label="主机" width="150" show-overflow-tooltip />

        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <span :class="['status-tag', row.statusType]">{{ row.status }}</span>
          </template>
        </el-table-column>

        <el-table-column label="最近检测" width="155">
          <template #default="{ row }">{{ row.lastCheck || '-' }}</template>
        </el-table-column>

        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button
              link
              type="primary"
              size="small"
              :disabled="testingId === row.id"
              @click.stop="handleTest(row)"
            >
              {{ testingId === row.id ? '测试中…' : '测试连接' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card v-if="testResult" shadow="never" class="section-card">
      <template #header>
        <span class="card-title">测试结果 — {{ testResult.name }}</span>
      </template>
      <pre class="result-json">{{ JSON.stringify(testResult.body, null, 2) }}</pre>
    </el-card>

    <!-- ==================== 说明 ==================== -->
    <div class="footnote">
      <strong>说明：</strong> V1.0 暂未支持检测策略持久化与导出报表，请直接使用上方「刷新」和「测试连接」。
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { dataSourceService } from '@/services/datasource'

const healthList = ref([])
const loading = ref(false)
const checkedAt = ref('')
const loadError = ref('')
const testingId = ref(null)
const testResult = ref(null)
const summary = ref({ healthy: 0, abnormal: 0, unknown: 0, total: 0 })

const loadHealth = async () => {
  loading.value = true
  loadError.value = ''
  try {
    const res = await dataSourceService.healthCheck()
    healthList.value = (res.items || []).map(ds => ({
      ...ds,
      host: `${ds.host}:${ds.port}`,
      status: ds.status === 'healthy' ? '正常' : ds.status === 'abnormal' ? '异常' : '未知',
      statusType: ds.status,
      lastCheck: ''
    }))
    summary.value = { healthy: res.healthy || 0, abnormal: res.abnormal || 0, unknown: res.unknown || 0, total: res.total || 0 }
    checkedAt.value = new Date().toLocaleString()
  } catch (e) {
    loadError.value = e.message || '加载失败'
  } finally {
    loading.value = false
  }
}

const handleRefresh = () => {
  loadHealth()
}

const handleTest = async (row) => {
  testingId.value = row.id
  testResult.value = null
  try {
    const res = await dataSourceService.testConnection(row.id)
    testResult.value = {
      id: row.id,
      name: row.name,
      success: res.reachable,
      latency: res.latency_ms,
      message: res.message,
      body: res
    }
    ElMessage.success(`测试完成: ${res.reachable ? '连接成功' : '连接失败'}`)
  } catch (e) {
    testResult.value = { id: row.id, name: row.name, success: false, latency: 0, message: e.message || '测试请求失败', body: {} }
    ElMessage.error('测试失败')
  } finally {
    testingId.value = null
  }
}

onMounted(() => {
  loadHealth()
})
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; display: block; gap: 0; }
.page-header { margin-bottom: 12px; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }
.page-actions { margin-bottom: 12px; }
.error-banner { margin-bottom: 12px; }

.section-card { margin-bottom: 8px; border-radius: 6px; border: 1px solid #e5e7eb; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__header) { padding: 10px 16px; border-bottom: 1px solid #f3f4f6; }
.section-card :deep(.el-card__body) { padding: 12px; }

.card-title { font-size: 13px; font-weight: 600; color: #1f2937; }
.card-head { display: flex; align-items: center; justify-content: space-between; }
.checked-ts { font-size: 12px; color: #86909C; }
.empty { color: #86909C; font-size: 13px; padding: 16px 0; text-align: center; }

.status-tag { display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 12px; white-space: nowrap; }
.status-tag.healthy { background: #DCFCE7; color: #166534; }
.status-tag.abnormal { background: #FEE2E2; color: #B91C1C; }
.status-tag.unknown { background: #FEF3C7; color: #92400E; }

.result-json { background: #0F172A; color: #E2E8F0; padding: 12px; border-radius: 6px; font-size: 12px; overflow: auto; max-height: 300px; margin: 0; }

.footnote { font-size: 12px; color: #86909C; padding: 12px 16px; background: #FAFAFA; border-radius: 6px; }
</style>
