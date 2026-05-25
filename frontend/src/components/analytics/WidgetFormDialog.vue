<template>
  <el-dialog v-model="visible" :title="isEdit ? '编辑图表' : '添加图表'" width="480px" :close-on-click-modal="false" @closed="resetForm">
    <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
      <el-form-item label="标题" prop="title">
        <el-input v-model="form.title" placeholder="例如：用户增长趋势" maxlength="64" show-word-limit />
      </el-form-item>
      <el-form-item label="类型" prop="chart_type">
        <el-select v-model="form.chart_type" placeholder="选择图表类型" class="w-full">
          <el-option v-for="t in CHART_TYPE_OPTIONS" :key="t.value" :label="t.label" :value="t.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="数据源"><el-tag size="small" type="info">mock</el-tag></el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" @click="handleSubmit" :loading="loading">{{ isEdit ? '保存' : '创建' }}</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { DEFAULT_WIDGET, CHART_TYPE_OPTIONS } from '@/constants/analytics'

const props = defineProps({ modelValue: Boolean, mode: { type: String, default: 'create' }, initialData: Object })
const emit = defineEmits(['update:modelValue', 'submit'])
const visible = computed({ get: () => props.modelValue, set: v => emit('update:modelValue', v) })
const isEdit = computed(() => props.mode === 'edit')
const formRef = ref(null)
const loading = ref(false)
const form = reactive(DEFAULT_WIDGET())
const rules = { title: [{ required: true, message: '请输入图表标题', trigger: 'blur' }], chart_type: [{ required: true, message: '请选择图表类型', trigger: 'change' }] }

function resetForm() { Object.assign(form, DEFAULT_WIDGET()); formRef.value?.resetFields() }
watch(() => props.modelValue, v => { if (v) { isEdit.value && props.initialData ? Object.assign(form, { title: props.initialData.title || '', chart_type: props.initialData.chart_type || '' }) : resetForm() } })
async function handleSubmit() { if (!formRef.value) return; try { await formRef.value.validate() } catch { return }; loading.value = true; try { emit('submit', { ...form }); visible.value = false } finally { loading.value = false } }
</script>

<style scoped>.w-full { width: 100% }</style>
