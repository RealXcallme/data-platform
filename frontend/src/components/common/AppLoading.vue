<template>
  <div class="al-root" :style="{ minHeight: fullHeight ? '300px' : '120px' }" v-loading="true" :element-loading-text="text" />
</template>

<script setup>
defineProps({
  text: { type: String, default: '加载中...' },
  fullHeight: { type: Boolean, default: false },
})
</script>
