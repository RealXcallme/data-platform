<template>
  <div class="pagination-wrap" v-if="total > 0">
    <el-pagination
      :current-page="page"
      :page-size="pageSize"
      :total="total"
      :page-sizes="pageSizes"
      layout="total, sizes, prev, pager, next"
      size="small"
      @update:current-page="v => $emit('update:page', v)"
      @update:page-size="v => { $emit('update:pageSize', v); $emit('change') }"
      @current-change="() => $emit('change')"
    />
  </div>
</template>

<script setup>
defineProps({
  page: { type: Number, required: true },
  pageSize: { type: Number, default: 20 },
  total: { type: Number, default: 0 },
  pageSizes: { type: Array, default: () => [10, 20, 50] },
})
defineEmits(['update:page', 'update:pageSize', 'change'])
</script>

<style scoped>
.pagination-wrap { display: flex; justify-content: flex-end; padding-top: 8px; }
</style>
