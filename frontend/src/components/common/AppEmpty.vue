<template>
  <div class="ae-root">
    <el-empty :description="description || '暂无数据'">
      <template v-if="actionText || $slots.actions" #default>
        <slot name="actions">
          <el-button type="primary" @click="$emit('action')">{{ actionText }}</el-button>
        </slot>
      </template>
    </el-empty>
  </div>
</template>

<script setup>
defineProps({
  description: { type: String, default: '' },
  actionText: { type: String, default: '' },
})
defineEmits(['action'])
</script>

<style scoped>
.ae-root { padding: 40px 0; }
</style>
