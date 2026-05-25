<template>
  <el-drawer
    v-model="visible"
    title="数据源详情"
    size="420px"
    :close-on-click-modal="true"
  >
    <template v-if="data">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="名称" label-class-name="desc-label">
          {{ data.name }}
        </el-descriptions-item>
        <el-descriptions-item label="类型">
          <el-tag size="small">{{ data.type }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="主机地址">{{ data.host }}:{{ data.port }}</el-descriptions-item>
        <el-descriptions-item label="数据库">{{ data.database || '-' }}</el-descriptions-item>
        <el-descriptions-item label="用户名">{{ data.username || '-' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <StatusTag :status="data.status" />
        </el-descriptions-item>
        <el-descriptions-item label="备注">{{ data.description || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDateTime(data.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="更新时间">{{ formatDateTime(data.updated_at) }}</el-descriptions-item>
      </el-descriptions>

      <div class="drawer-actions">
        <el-button @click="$emit('edit', data.id)">编辑</el-button>
        <el-button @click="$emit('test', data.id)" :loading="testLoading">测试连接</el-button>
      </div>
    </template>

    <el-empty v-else description="未选择数据源" />
  </el-drawer>
</template>

<script setup>
import { computed } from 'vue'
import { formatDateTime } from '@/utils/format'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  data: { type: Object, default: null },
  testLoading: { type: Boolean, default: false }
})
const emit = defineEmits(['update:modelValue', 'edit', 'test'])

const visible = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v)
})

// formatDateTime 来自 @/utils/format
</script>

<style scoped>
.desc-label {
  width: 80px;
}

.drawer-actions {
  margin-top: 24px;
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}
</style>
