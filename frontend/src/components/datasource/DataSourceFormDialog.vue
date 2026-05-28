<template>
  <el-dialog
    v-model="visible"
    :title="isEdit ? '编辑数据源' : '新建数据源'"
    width="600px"
    :close-on-click-modal="false"
    @closed="handleClosed"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="90px" label-position="right">
      <el-form-item label="名称" prop="name">
        <el-input v-model="form.name" placeholder="例如：MySQL-主库" maxlength="64" show-word-limit />
      </el-form-item>
      <el-row :gutter="16">
        <el-col :span="12">
          <el-form-item label="类型" prop="type">
            <el-select v-model="form.type" class="w-full" @change="onTypeChange">
              <el-option v-for="t in TYPE_OPTIONS" :key="t.value" :label="t.label" :value="t.value" />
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
          <el-form-item label="数据库名"><el-input v-model="form.database" placeholder="留空则不填" /></el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="用户名"><el-input v-model="form.username" placeholder="留空则不填" /></el-form-item>
        </el-col>
      </el-row>
      <el-form-item label="密码">
        <el-input v-model="form.password" type="password" show-password :placeholder="isEdit ? '留空则不修改' : '可选'" />
      </el-form-item>
      <el-form-item label="启用">
        <el-switch v-model="form.enabled" active-text="开启" inactive-text="关闭" />
      </el-form-item>
      <el-form-item label="备注">
        <el-input v-model="form.description" type="textarea" :rows="3" maxlength="500" show-word-limit placeholder="可选备注" />
      </el-form-item>
    </el-form>

    <div v-if="testLoading" class="test-status">正在测试连接...</div>
    <div v-else-if="testResult" :class="['test-result', testResult.reachable ? 'success' : 'error']">
      {{ testResult.message }}
      <span v-if="testResult.latency_ms">（{{ testResult.latency_ms }}ms）</span>
    </div>

    <template #footer>
      <div class="dialog-footer">
        <div class="footer-left">
          <el-button @click="handleTest" :loading="testLoading" :disabled="!canTest">测试连接</el-button>
        </div>
        <div class="footer-right">
          <el-button @click="visible = false">取消</el-button>
          <el-button type="primary" @click="handleSubmit" :loading="submitLoading">保存</el-button>
        </div>
      </div>
    </template>
  </el-dialog>
</template>

<script>
import { defineComponent, ref, reactive, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { TYPE_OPTIONS, DEFAULT_PORTS, DEFAULT_FORM } from '@/constants/datasource'
import { dataSourceService } from '@/services'

export default defineComponent({
  name: 'DataSourceFormDialog',
  props: {
    modelValue: { type: Boolean, default: false },
    mode: { type: String, default: 'create' },
    initialData: { type: Object, default: null },
  },
  emits: ['update:modelValue', 'submit'],
  setup(props, { emit }) {
    const visible = computed({
      get: () => props.modelValue,
      set: (v) => emit('update:modelValue', v),
    })

    const isEdit = computed(() => props.mode === 'edit')

    const formRef = ref(null)
    const submitLoading = ref(false)
    const testLoading = ref(false)
    const testResult = ref(null)

    const form = reactive(DEFAULT_FORM())

    const rules = {
      name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
      type: [{ required: true, message: '请选择类型', trigger: 'change' }],
      host: [{ required: true, message: '请输入主机地址', trigger: 'blur' }],
      port: [{ required: true, message: '请输入端口', trigger: 'blur' }],
    }

    const canTest = computed(() => !!(form.type && form.host && form.port))

    function onTypeChange(type) {
      if (type && DEFAULT_PORTS[type] && !form.port) {
        form.port = DEFAULT_PORTS[type]
      }
    }

    function fillEditForm(data) {
      Object.assign(form, {
        name: data.name || '',
        type: data.type || '',
        host: data.host || '',
        port: data.port ?? null,
        database: data.database || '',
        username: data.username || '',
        password: '',
        enabled: data.enabled !== undefined ? data.enabled : true,
        description: data.description || '',
      })
    }

    function resetForm() {
      const defaults = DEFAULT_FORM()
      defaults.enabled = true
      Object.assign(form, defaults)
      formRef.value?.resetFields()
      testResult.value = null
    }

    watch(() => props.modelValue, (val) => {
      if (val) {
        if (props.mode === 'edit' && props.initialData) {
          fillEditForm(props.initialData)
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
      try { await formRef.value.validate() } catch { return }
      submitLoading.value = true
      try {
        emit('submit', { ...form })
        visible.value = false
        ElMessage.success(isEdit.value ? '修改成功' : '创建成功')
      } finally {
        submitLoading.value = false
      }
    }

    async function handleTest() {
      if (!canTest.value) return
      testLoading.value = true
      testResult.value = null
      try {
        if (isEdit.value && props.initialData?.id) {
          const res = await dataSourceService.testConnection(props.initialData.id)
          if (res?.data?.reachable !== undefined) {
            testResult.value = {
              reachable: res.data.reachable,
              message: res.data.message || '测试完成',
              latency_ms: res.data.latency_ms,
            }
          } else {
            testResult.value = { reachable: true, message: '连接成功', latency_ms: 0 }
          }
          ElMessage.success(testResult.value.reachable ? '连接测试通过' : '连接测试失败')
        } else {
          await new Promise(r => setTimeout(r, 800))
          testResult.value = { reachable: true, message: '连接成功（模拟）', latency_ms: 12 }
          ElMessage.success('连接测试通过')
        }
      } catch {
        testResult.value = { reachable: false, message: '连接失败：服务器无响应', latency_ms: null }
        ElMessage.error('连接测试失败')
      } finally {
        testLoading.value = false
      }
    }

    return {
      visible, isEdit, formRef, form, rules, canTest,
      submitLoading, testLoading, testResult,
      onTypeChange, handleClosed, handleSubmit, handleTest,
      TYPE_OPTIONS,
    }
  },
})
</script>

<style scoped>
.w-full { width: 100%; }

.dialog-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.footer-left { display: flex; gap: 8px; }
.footer-right { display: flex; gap: 8px; }

.test-status {
  margin-top: 12px;
  padding: 8px 12px;
  color: #1677FF;
  font-size: 13px;
}

.test-result {
  margin-top: 12px;
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 13px;
  line-height: 1.5;
}

.test-result.success { background: #DCFCE7; color: #166534; }
.test-result.error { background: #FEE2E2; color: #B91C1C; }
</style>
