<template>
  <el-tag :type="info.tagType" size="small" :effect="effect">
    {{ info.label }}
  </el-tag>
</template>

<script setup>
import { computed } from 'vue'
import { STATUS_MAP } from '@/constants/sync'

const props = defineProps({
  status: { type: String, default: 'paused' },
  effect: { type: String, default: 'light' }
})

const info = computed(() => STATUS_MAP[props.status] || STATUS_MAP.paused)
</script>
