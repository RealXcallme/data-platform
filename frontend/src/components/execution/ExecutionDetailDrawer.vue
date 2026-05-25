<template>
  <el-drawer v-model="visible" title="执行详情" size="440px" :close-on-click-modal="true">
    <template v-if="data">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="任务名称">{{ data.task_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="数据源">{{ data.datasource_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="执行状态">
          <el-tag :type="runTag(data.status)" size="small">{{ runLabel(data.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="触发方式">
          <el-tag size="small" :type="data.trigger_type === 'scheduled' ? '' : 'info'" effect="plain">
            {{ data.trigger_type === 'scheduled' ? '定时' : '手动' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="开始时间">{{ formatDateTime(data.started_at, 'full') }}</el-descriptions-item>
        <el-descriptions-item label="结束时间">{{ formatDateTime(data.finished_at, 'full') }}</el-descriptions-item>
        <el-descriptions-item label="耗时">{{ data.duration_seconds ? data.duration_seconds + 's' : '-' }}</el-descriptions-item>
        <el-descriptions-item label="同步行数">{{ data.rows_synced?.toLocaleString() || '-' }}</el-descriptions-item>
        <el-descriptions-item v-if="data.error_message" label="错误信息">
          <span class="error-msg">{{ data.error_message }}</span>
        </el-descriptions-item>
      </el-descriptions>
    </template>
    <el-empty v-else description="未选择记录" />
  </el-drawer>
</template>

<script setup>
import { computed } from 'vue'
import { formatDateTime } from '@/utils/format'
import { RUN_STATUS_MAP } from '@/constants/execution'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  data: { type: Object, default: null }
})
const emit = defineEmits(['update:modelValue'])

const visible = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v)
})

function runTag(status) { return RUN_STATUS_MAP[status]?.tagType || 'info' }
function runLabel(status) { return RUN_STATUS_MAP[status]?.label || status }
</script>

<style scoped>
.error-msg { color: #EF4444; font-size: 13px; word-break: break-all; }
</style>
