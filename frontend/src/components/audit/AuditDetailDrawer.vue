<template>
  <el-drawer v-model="visible" title="审计详情" size="440px">
    <template v-if="data">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="模块"><el-tag size="small">{{ data.module }}</el-tag></el-descriptions-item>
        <el-descriptions-item label="操作"><el-tag size="small" :type="data.action==='delete'?'danger':data.action==='run'?'warning':data.action==='login'?'info':''">{{ data.action }}</el-tag></el-descriptions-item>
        <el-descriptions-item label="资源类型">{{ data.resource_type || '-' }}</el-descriptions-item>
        <el-descriptions-item label="资源名称">{{ data.resource_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="操作者">{{ data.operator }}</el-descriptions-item>
        <el-descriptions-item label="角色">{{ data.role || '-' }}</el-descriptions-item>
        <el-descriptions-item label="方法">{{ data.method }}</el-descriptions-item>
        <el-descriptions-item label="路径">{{ data.path }}</el-descriptions-item>
        <el-descriptions-item label="IP">{{ data.ip || '-' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag size="small" :type="data.status==='success'?'success':'danger'">{{ data.status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="时间">{{ formatDateTime(data.created_at, 'full') }}</el-descriptions-item>
        <el-descriptions-item v-if="data.error_message" label="错误信息">
          <span class="d-error">{{ data.error_message }}</span>
        </el-descriptions-item>
      </el-descriptions>
    </template>
    <el-empty v-else description="未选择记录" />
  </el-drawer>
</template>

<script setup>
import { computed } from 'vue'; import { formatDateTime } from '@/utils/format'
const props = defineProps({ modelValue: Boolean, data: Object })
const emit = defineEmits(['update:modelValue'])
const visible = computed({ get: () => props.modelValue, set: v => emit('update:modelValue', v) })
</script>
<style scoped>.d-error{color:#EF4444;font-size:13px;word-break:break-all}</style>
