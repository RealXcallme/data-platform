<template>
  <el-dialog
    v-model="visible"
    :title="isEdit ? '编辑流程' : '新建流程'"
    width="500px"
    :close-on-click-modal="false"
    @closed="handleClosed"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
      <el-form-item label="名称" prop="name">
        <el-input v-model="form.name" placeholder="例如：用户数据清洗流程" maxlength="64" show-word-limit />
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" :rows="3" maxlength="500" show-word-limit placeholder="可选" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" @click="handleSubmit" :loading="submitLoading">
        {{ isEdit ? '保存' : '创建' }}
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { DEFAULT_FORM } from '@/constants/etl'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  mode: { type: String, default: 'create' },
  initialData: { type: Object, default: null }
})
const emit = defineEmits(['update:modelValue', 'submit'])

const visible = computed({ get: () => props.modelValue, set: (v) => emit('update:modelValue', v) })
const isEdit = computed(() => props.mode === 'edit')
const formRef = ref(null)
const submitLoading = ref(false)
const form = reactive(DEFAULT_FORM())

const rules = {
  name: [
    { required: true, message: '请输入流程名称', trigger: 'blur' },
    { min: 2, max: 64, message: '长度 2-64 个字符', trigger: 'blur' }
  ]
}

function resetForm() {
  Object.assign(form, DEFAULT_FORM())
  formRef.value?.resetFields()
}

function fillForm(data) {
  Object.assign(form, { name: data.name || '', description: data.description || '' })
}

watch(() => props.modelValue, (val) => {
  if (val) {
    if (isEdit.value && props.initialData) fillForm(props.initialData)
    else resetForm()
  }
})

function handleClosed() { resetForm() }

async function handleSubmit() {
  if (!formRef.value) return
  try { await formRef.value.validate() } catch { return }
  submitLoading.value = true
  try {
    emit('submit', { ...form })
    visible.value = false
  } finally {
    submitLoading.value = false
  }
}
</script>
