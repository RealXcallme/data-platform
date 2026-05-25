<template>
  <el-dialog v-model="visible" :title="isEdit ? '编辑空间' : '新建空间'" width="480px" :close-on-click-modal="false" @closed="resetForm">
    <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
      <el-form-item label="名称" prop="name">
        <el-input v-model="form.name" placeholder="例如：数据团队协作空间" maxlength="64" show-word-limit />
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" :rows="3" maxlength="500" show-word-limit placeholder="可选" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" @click="handleSubmit" :loading="loading">{{ isEdit ? '保存' : '创建' }}</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { DEFAULT_WORKSPACE } from '@/constants/collaboration'

const props = defineProps({ modelValue: Boolean, mode: { type: String, default: 'create' }, initialData: Object })
const emit = defineEmits(['update:modelValue', 'submit'])
const visible = computed({ get: () => props.modelValue, set: v => emit('update:modelValue', v) })
const isEdit = computed(() => props.mode === 'edit')
const formRef = ref(null); const loading = ref(false)
const form = reactive(DEFAULT_WORKSPACE())
const rules = { name: [{ required: true, message: '请输入空间名称', trigger: 'blur' }, { min: 2, max: 64, message: '长度 2-64', trigger: 'blur' }] }

function resetForm() { Object.assign(form, DEFAULT_WORKSPACE()); formRef.value?.resetFields() }
watch(() => props.modelValue, v => { if (v) { isEdit.value && props.initialData ? Object.assign(form, { name: props.initialData.name || '', description: props.initialData.description || '' }) : resetForm() } })
async function handleSubmit() { if (!formRef.value) return; try { await formRef.value.validate() } catch { return }; loading.value = true; try { emit('submit', { ...form }); visible.value = false } finally { loading.value = false } }
</script>
