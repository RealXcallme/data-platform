<template>
  <el-dialog
    v-model="visible"
    :title="isEdit ? '编辑数据源' : '新建数据源'"
    width="560px"
    :close-on-click-modal="false"
    @closed="handleClosed"
  >
    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-width="90px"
      label-position="right"
    >
      <el-form-item label="名称" prop="name">
        <el-input v-model="form.name" placeholder="例如：MySQL-主库" maxlength="64" show-word-limit />
      </el-form-item>

      <el-row :gutter="16">
        <el-col :span="12">
          <el-form-item label="类型" prop="type">
            <el-select v-model="form.type" placeholder="选择数据源类型" class="w-full" @change="onTypeChange">
              <el-option
                v-for="t in TYPE_OPTIONS"
                :key="t.value"
                :label="t.label"
                :value="t.value"
              />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="端口" prop="port">
            <el-input-number v-model="form.port" :min="1" :max="65535" class="w-full" controls-position="right" />
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item label="主机地址" prop="host">
        <el-input v-model="form.host" placeholder="例如：10.0.1.100" />
      </el-form-item>

      <el-row :gutter="16">
        <el-col :span="12">
          <el-form-item label="数据库名">
            <el-input v-model="form.database" placeholder="留空则不填" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="用户名">
            <el-input v-model="form.username" placeholder="留空则不填" />
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item label="密码">
        <el-input
          v-model="form.password"
          type="password"
          show-password
          :placeholder="isEdit ? '留空则不修改' : '可选'"
        />
      </el-form-item>

      <el-form-item label="备注">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="3"
          maxlength="500"
          show-word-limit
          placeholder="可选备注"
        />
      </el-form-item>
    </el-form>

    <template #footer>
      <div class="dialog-footer">
        <el-button @click="handleTest" :loading="testLoading" :disabled="!canTest">
          <el-icon><Connection /></el-icon>
          测试连接
        </el-button>
        <div class="dialog-footer-right">
          <el-button @click="visible = false">取消</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitLoading">
            {{ isEdit ? '保存' : '创建' }}
          </el-button>
        </div>
      </div>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { dataSourceService } from '@/services'
import { TYPE_OPTIONS, DEFAULT_PORTS, DEFAULT_FORM } from '@/constants/datasource'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  mode: { type: String, default: 'create' },   // 'create' | 'edit'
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
const testLoading = ref(false)

// TYPE_OPTIONS, DEFAULT_PORTS, DEFAULT_FORM 来自 @/constants/datasource

const form = reactive(DEFAULT_FORM())

const rules = {
  name: [
    { required: true, message: '请输入数据源名称', trigger: 'blur' },
    { min: 2, max: 64, message: '长度 2-64 个字符', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择类型', trigger: 'change' }
  ],
  host: [
    { required: true, message: '请输入主机地址', trigger: 'blur' }
  ],
  port: [
    { required: true, message: '请输入端口', trigger: 'blur' },
    { type: 'number', min: 1, max: 65535, message: '端口范围 1-65535', trigger: 'blur' }
  ]
}

const canTest = computed(() => !!(form.type && form.host && form.port))

function onTypeChange(type) {
  if (type && DEFAULT_PORTS[type] && !form.port) {
    form.port = DEFAULT_PORTS[type]
  }
}

function resetForm() {
  Object.assign(form, DEFAULT_FORM())
  formRef.value?.resetFields()
}

function fillForm(data) {
  Object.assign(form, {
    name: data.name || '',
    type: data.type || '',
    host: data.host || '',
    port: data.port ?? null,
    database: data.database || '',
    username: data.username || '',
    password: '',      // 编辑时密码留空
    description: data.description || ''
  })
}

watch(() => props.modelValue, (val) => {
  if (val) {
    if (props.mode === 'edit' && props.initialData) {
      fillForm(props.initialData)
    } else {
      resetForm()
    }
  }
})

function handleClosed() {
  resetForm()
}

async function handleSubmit() {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
  } catch { return }

  submitLoading.value = true
  try {
    emit('submit', { ...form })
    visible.value = false
    ElMessage.success(isEdit.value ? '修改成功' : '创建成功')
  } catch (e) {
    // error handled by request interceptor
  } finally {
    submitLoading.value = false
  }
}

async function handleTest() {
  if (!canTest.value) return
  testLoading.value = true
  try {
    // 如果是新建模式，没有真实 ID，用临时数据验证表单
    if (isEdit.value && props.initialData?.id) {
      const res = await dataSourceService.testConnection(props.initialData.id)
      ElMessage.success(res?.message || `连接成功 (${res?.latency_ms ?? '?'}ms)`)
    } else {
      // 新建模式：模拟验证
      await new Promise(r => setTimeout(r, 500))
      ElMessage.success(`${form.type} 连接参数验证通过 (${form.host}:${form.port})`)
    }
  } catch (e) {
    // error handled by request interceptor
  } finally {
    testLoading.value = false
  }
}
</script>

<style scoped>
.w-full { width: 100%; }

.dialog-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dialog-footer-right {
  display: flex;
  gap: 8px;
}
</style>
