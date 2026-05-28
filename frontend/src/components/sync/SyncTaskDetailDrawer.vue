<template>
  <el-drawer
    v-model="visible"
    title="同步任务详情"
    size="480px"
    :close-on-click-modal="true"
  >
    <template v-if="data">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="任务名称">{{ data.name }}</el-descriptions-item>
        <el-descriptions-item label="数据源">{{ data.datasource_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="同步模式">
          <el-tag size="small" :type="data.mode === 'incremental' ? 'warning' : ''">
            {{ data.mode === 'incremental' ? '增量同步' : '全量同步' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="目标表">{{ data.target_table }}</el-descriptions-item>
        <el-descriptions-item label="主键字段">{{ data.primary_key || 'id' }}</el-descriptions-item>
        <el-descriptions-item v-if="data.incremental_field" label="增量字段">{{ data.incremental_field }}</el-descriptions-item>
        <el-descriptions-item label="执行频次">{{ freqLabel(data.frequency) }}</el-descriptions-item>
        <el-descriptions-item v-if="data.cron_expression" label="Cron">{{ data.cron_expression }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <SyncStatusTag :status="data.status" />
        </el-descriptions-item>
        <el-descriptions-item label="最近执行">{{ formatDateTime(data.last_run_at) }}</el-descriptions-item>
        <el-descriptions-item label="下次执行">{{ formatDateTime(data.next_run_at) }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDateTime(data.created_at) }}</el-descriptions-item>
      </el-descriptions>

      <!-- 执行历史 -->
      <div class="history-section">
        <h4 class="history-title">执行历史 (最近 5 条)</h4>
        <el-table v-if="history.length" :data="history" size="small" class="history-table">
          <el-table-column label="时间" width="140">
            <template #default="{ row }">{{ formatDateTime(row.started_at) }}</template>
          </el-table-column>
          <el-table-column label="状态" width="70">
            <template #default="{ row }">
              <el-tag :type="runTag(row.status)" size="small">{{ runLabel(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="耗时" width="80">
            <template #default="{ row }">{{ row.duration_seconds ? row.duration_seconds + 's' : '-' }}</template>
          </el-table-column>
          <el-table-column label="行数" width="80">
            <template #default="{ row }">{{ row.rows_synced?.toLocaleString() || '-' }}</template>
          </el-table-column>
        </el-table>
        <el-empty v-else description="暂无执行记录" :image-size="60" />
      </div>

      <div class="drawer-actions">
        <el-button
          :type="data.status === 'enabled' ? 'warning' : 'success'"
          @click="$emit('toggle', data.id)"
        >
          {{ data.status === 'enabled' ? '暂停' : '启用' }}
        </el-button>
        <el-button type="primary" @click="$emit('execute', data.id)">执行一次</el-button>
        <el-button @click="$emit('edit', data.id)">编辑</el-button>
      </div>
    </template>

    <el-empty v-else description="未选择任务" />
  </el-drawer>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { RUN_STATUS_MAP } from '@/constants/sync'
import { FREQUENCY_OPTIONS } from '@/constants/sync'
import { syncTaskService } from '@/services'
import { formatDateTime } from '@/utils/format'
import SyncStatusTag from '@/components/sync/SyncStatusTag.vue'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  data: { type: Object, default: null }
})
const emit = defineEmits(['update:modelValue', 'edit', 'execute', 'toggle'])

const visible = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v)
})

const history = ref([])

function freqLabel(v) {
  return FREQUENCY_OPTIONS.find(f => f.value === v)?.label || v
}

function runTag(status) {
  return RUN_STATUS_MAP[status]?.tagType || 'info'
}
function runLabel(status) {
  return RUN_STATUS_MAP[status]?.label || status
}

async function fetchHistory() {
  if (!props.data?.id) { history.value = []; return }
  try {
    const res = await syncTaskService.getHistory(props.data.id)
    history.value = (res.items || []).slice(0, 5)
  } catch {
    history.value = []
  }
}

watch(() => props.data?.id, (id) => {
  if (id) fetchHistory()
})

defineExpose({ fetchHistory })
</script>

<style scoped>
.history-section {
  margin-top: 24px;
}

.history-title {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 12px 0;
}

.history-table {
  border-radius: 6px;
  overflow: hidden;
}

.drawer-actions {
  margin-top: 24px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
</style>
