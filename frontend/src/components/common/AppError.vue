<template>
  <div class="ae-card">
    <el-result icon="error" title="加载失败" :sub-title="error">
      <template #extra>
        <slot name="actions">
          <el-button type="primary" @click="$emit('retry')">重试</el-button>
        </slot>
      </template>
    </el-result>
  </div>
</template>

<script setup>
defineProps({ error: { type: String, default: '未知错误' } })
defineEmits(['retry'])
</script>

<style scoped>
.ae-card { background: #FFF; border-radius: 12px; padding: 40px; }
</style>
