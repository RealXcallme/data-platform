<template>
  <el-dialog
    v-model="visible"
    :title="isEdit ? '编辑同步任务' : '新建同步任务'"
    width="600px"
    :close-on-click-modal="false"
    @closed="handleClosed"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="110px" label-position="right">
      <el-form-item label="任务名称" prop="name">
        <el-input v-model="form.name" placeholder="例如：MySQL用户全量同步" maxlength="64" show-word-limit />
      </el-form-item>

      <el-form-item label="数据源" prop="datasource_id">
        <el-select v-model="form.datasource_id" placeholder="选择数据源" class="w-full" filterable>
          <el-option
            v-for="ds in datasourceOptions"
            :key="ds.id"
            :label="`${ds.name} (${ds.type})`"
            :value="ds.id"
          />
        </el-select>
      </el-form-item>

      <el-row :gutter="16">
        <el-col :span="12">
          <el-form-item label="同步模式" prop="mode">
            <el-select v-model="form.mode" placeholder="选择模式" class="w-full" @change="onModeChange">
              <el-option v-for="m in MODE_OPTIONS" :key="m.value" :label="m.label" :value="m.value" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="目标表" prop="target_table">
            <el-input v-model="form.target_table" placeholder="例如：ods_users" />
          </el-form-item>
        </el-col>
      </el-row>

      <el-row :gutter="16">
        <el-col :span="12">
          <el-form-item label="主键字段">
            <el-input v-model="form.primary_key" placeholder="默认 id" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item v-if="form.mode === 'incremental'" label="增量字段" prop="incremental_field">
            <el-input v-model="form.incremental_field" placeholder="例如：updated_at" />
          </el-form-item>
        </el-col>
      </el-row>

      <el-row :gutter="16">
        <el-col :span="12">
          <el-form-item label="执行频次" prop="frequency">
            <el-select v-model="form.frequency" placeholder="选择频次" class="w-full" @change="onFrequencyChange">
              <el-option v-for="f in FREQUENCY_OPTIONS" :key="f.value" :label="f.label" :value="f.value" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item v-if="form.frequency === 'cron'" label="Cron 表达式" prop="cron_expression">
            <el-input v-model="form.cron_expression" placeholder="例如：0 2 * * *" />
          </el-form-item>
        </el-col>
      </el-row>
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
import { ElMessage } from 'element-plus'
import { dataSourceService } from '@/services'
import { MODE_OPTIONS, FREQUENCY_OPTIONS, DEFAULT_FORM } from '@/constants/sync'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  mode: { type: String, default: 'create' },
  initialData: { type: Object, default: null }
})
const emit = defineEmits(['update:modelValue', 'submit'])

const visible = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v)
})

const isEdit = computed(() => props.mode === 'edit')

const formRef = ref(null)
const submitLoading = ref(false)
const datasourceOptions = ref([])

const form = reactive(DEFAULT_FORM())

const rules = computed(() => ({
  name: [
    { required: true, message: '请输入任务名称', trigger: 'blur' },
    { min: 2, max: 64, message: '长度 2-64 个字符', trigger: 'blur' }
  ],
  datasource_id: [
    { required: true, message: '请选择数据源', trigger: 'change' }
  ],
  mode: [
    { required: true, message: '请选择同步模式', trigger: 'change' }
  ],
  target_table: [
    { required: true, message: '请输入目标表名', trigger: 'blur' }
  ],
  incremental_field: form.mode === 'incremental'
    ? [{ required: true, message: '增量模式下增量字段必填', trigger: 'blur' }]
    : [],
  frequency: [
    { required: true, message: '请选择执行频次', trigger: 'change' }
  ],
  cron_expression: form.frequency === 'cron'
    ? [{ required: true, message: 'Cron 频次下表达式必填', trigger: 'blur' }]
    : [],
}))

async function fetchDatasources() {
  try {
    const res = await dataSourceService.list({ page_size: 200 })
    datasourceOptions.value = res.items || []
  } catch {
    datasourceOptions.value = []
  }
}

function onModeChange(mode) {
  if (mode !== 'incremental') form.incremental_field = ''
  formRef.value?.clearValidate(['incremental_field'])
}

function onFrequencyChange(freq) {
  if (freq !== 'cron') form.cron_expression = ''
  formRef.value?.clearValidate(['cron_expression'])
}

function resetForm() {
  Object.assign(form, DEFAULT_FORM())
  formRef.value?.resetFields()
}

function fillForm(data) {
  Object.assign(form, {
    name: data.name || '',
    datasource_id: data.datasource_id ?? null,
    mode: data.mode || '',
    target_table: data.target_table || '',
    primary_key: data.primary_key || 'id',
    incremental_field: data.incremental_field || '',
    frequency: data.frequency || 'manual',
    cron_expression: data.cron_expression || '',
  })
}

watch(() => props.modelValue, (val) => {
  if (val) {
    fetchDatasources()
    if (props.mode === 'edit' && props.initialData) {
      fillForm(props.initialData)
    } else {
      resetForm()
    }
  }
})

function handleClosed() { resetForm() }

async function handleSubmit() {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
  } catch { return }

  submitLoading.value = true
  try {
    emit('submit', { ...form })
    visible.value = false
  } catch {
    // handled by request interceptor
  } finally {
    submitLoading.value = false
  }
}
</script>

<style scoped>
.w-full { width: 100%; }
</style>
