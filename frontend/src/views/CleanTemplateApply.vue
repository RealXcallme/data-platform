<template>
  <div class="page-container">
    <div class="page-header">
      <div>
        <h1>清洗模板</h1>
        <p>从模板库选择，应用到现有 ETL 流程；也可新建自定义模板入库。</p>
      </div>
      <el-button :loading="loading" @click="loadAll">刷新</el-button>
    </div>
    <div v-if="loadError" class="error-banner">{{ loadError }}</div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">模板库 ({{ templates.length }})</span>
      </template>
      <div v-if="!templates.length && !loading" class="empty">暂无模板</div>
      <table v-else class="data-table">
        <thead>
          <tr><th>ID</th><th>名称</th><th>分类</th><th>规则数</th><th>必填字段</th><th>类型</th><th>操作</th></tr>
        </thead>
        <tbody>
          <tr v-for="t in templates" :key="t.id">
            <td><code>{{ t.id }}</code></td>
            <td>{{ t.name }}</td>
            <td>{{ t.category }}</td>
            <td>{{ (t.rules || []).length }}</td>
            <td><small>{{ (t.required_fields || []).join(', ') || '-' }}</small></td>
            <td>{{ t.builtin ? '内置' : '自定义' }}</td>
            <td><el-button link type="primary" size="small" @click="openApply(t)">应用</el-button></td>
          </tr>
        </tbody>
      </table>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">新建自定义模板</span>
      </template>
      <el-form label-position="top" label-width="auto" class="form-grid">
        <el-form-item label="名称">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category" class="w-full">
            <el-option label="通用" value="general" />
            <el-option label="金融交易" value="finance" />
            <el-option label="行为日志" value="behavior" />
            <el-option label="IoT 数据" value="iot" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述" class="form-full">
          <el-input v-model="form.description" />
        </el-form-item>
        <el-form-item label="规则 JSON（数组）" class="form-full">
          <el-input v-model="form.rulesJson" type="textarea" :rows="4" placeholder='[{"type":"deduplicate","key":"id"}]' />
        </el-form-item>
        <el-form-item label="必填字段（逗号分隔）" class="form-full">
          <el-input v-model="form.requiredFields" placeholder="user_id,timestamp" />
        </el-form-item>
      </el-form>
      <div class="actions">
        <el-button type="primary" :loading="creating" @click="createTemplate">
          保存模板
        </el-button>
      </div>
      <div v-if="createMsg" :class="['msg', createOk ? 'ok' : 'err']">{{ createMsg }}</div>
    </el-card>

    <el-card v-if="applyTarget" shadow="never" class="section-card">
      <template #header>
        <span class="card-title">应用模板 — {{ applyTarget.name }}</span>
      </template>
      <el-form label-position="top" label-width="auto" class="form-grid">
        <el-form-item label="目标 ETL 流程">
          <el-select v-model="applyForm.etl_flow_id" class="w-full">
            <el-option v-for="f in flows" :key="f.id" :label="`#${f.id} ${f.name}`" :value="f.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="字段映射 JSON（可选）" class="form-full">
          <el-input v-model="applyForm.mappingJson" type="textarea" :rows="3" placeholder='{"old_field":"new_field"}' />
        </el-form-item>
      </el-form>
      <div class="actions">
        <el-button @click="applyTarget = null">取消</el-button>
        <el-button type="primary" :loading="applying" @click="doApply">
          应用到流程
        </el-button>
      </div>
      <div v-if="applyMsg" :class="['msg', applyOk ? 'ok' : 'err']">{{ applyMsg }}</div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { templateService, etlService } from '@/services'

const templates = ref([])
const flows = ref([])
const loading = ref(false)
const loadError = ref('')

const form = reactive({ name: '', category: 'general', description: '', rulesJson: '[]', requiredFields: '' })
const creating = ref(false); const createMsg = ref(''); const createOk = ref(false)

const applyTarget = ref(null)
const applyForm = reactive({ etl_flow_id: null, mappingJson: '{}' })
const applying = ref(false); const applyMsg = ref(''); const applyOk = ref(false)

async function loadAll() {
  loading.value = true; loadError.value = ''
  try {
    const [t, f] = await Promise.allSettled([
      templateService.list(),
      etlService.list({ page: 1, page_size: 100 }),
    ])
    templates.value = t.status === 'fulfilled' ? (t.value?.items || []) : []
    flows.value = f.status === 'fulfilled' ? (f.value?.items || []) : []
    if (t.status === 'rejected') loadError.value = '模板加载失败'
  } finally { loading.value = false }
}

async function createTemplate() {
  if (!form.name.trim()) { createOk.value = false; createMsg.value = '请填写名称'; return }
  let rules = []
  try { rules = JSON.parse(form.rulesJson || '[]') } catch { createOk.value = false; createMsg.value = 'rules JSON 解析失败'; return }
  creating.value = true; createMsg.value = ''
  try {
    await templateService.create({
      name: form.name, category: form.category,
      description: form.description, rules,
      required_fields: form.requiredFields.split(',').map(s => s.trim()).filter(Boolean),
    })
    createOk.value = true; createMsg.value = '已保存'
    form.name = ''; form.description = ''; form.rulesJson = '[]'; form.requiredFields = ''
    await loadAll()
  } catch (e) {
    createOk.value = false; createMsg.value = e?.message || '保存失败'
  } finally { creating.value = false }
}

function openApply(t) {
  applyTarget.value = t
  applyForm.etl_flow_id = flows.value[0]?.id || null
  applyForm.mappingJson = '{}'
  applyMsg.value = ''
}

async function doApply() {
  if (!applyForm.etl_flow_id) { applyOk.value = false; applyMsg.value = '请选择 ETL 流程'; return }
  let mapping = {}
  try { mapping = JSON.parse(applyForm.mappingJson || '{}') } catch { applyOk.value = false; applyMsg.value = '字段映射 JSON 解析失败'; return }
  applying.value = true; applyMsg.value = ''
  try {
    const r = await templateService.apply({
      template_id: applyTarget.value.id,
      etl_flow_id: applyForm.etl_flow_id,
      field_mapping: mapping,
    })
    applyOk.value = true
    applyMsg.value = `已应用 ${r?.rules_applied || 0} 条规则到 ETL 流程 #${applyForm.etl_flow_id}`
  } catch (e) {
    applyOk.value = false; applyMsg.value = e?.message || '应用失败'
  } finally { applying.value = false }
}

onMounted(loadAll)
</script>

<style scoped>
.page-container {
  padding: 16px;
  min-height: calc(100vh - 56px);
  background: #f5f7fa;
  display: block;
  gap: 0;
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 12px;
}

.page-header > div:first-child {
  flex: 1;
}

.page-header h1 {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 4px;
  color: #1f2937;
}

.page-header p {
  font-size: 12px;
  color: #6b7280;
  margin: 0;
}

.error-banner {
  background: #fef2f2;
  color: #b91c1c;
  padding: 10px 16px;
  border: 1px solid #fecaca;
  border-radius: 8px;
  margin-bottom: 16px;
  font-size: 13px;
}

.section-card {
  margin-bottom: 8px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  background: #ffffff;
  box-shadow: 0 1px 2px rgba(0,0,0,.03);
}

.section-card :deep(.el-card__header) {
  padding: 10px 16px;
  border-bottom: 1px solid #f3f4f6;
}

.section-card :deep(.el-card__body) {
  padding: 12px;
}

.card-title {
  font-size: 13px;
  font-weight: 600;
  color: #1f2937;
}

.empty {
  color: #9ca3af;
  font-size: 13px;
  padding: 16px 0;
  text-align: center;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.data-table th,
.data-table td {
  padding: 10px 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
}

.data-table th {
  color: #374151;
  font-weight: 600;
  font-size: 13px;
  background: #f9fafb;
}

.data-table td {
  color: #374151;
}

.data-table tbody tr:hover {
  background: #fafafa;
}

.data-table code {
  background: #f3f4f6;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
  color: #6b7280;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}

.form-grid :deep(.el-form-item) {
  margin-bottom: 0;
}

.form-grid :deep(.el-form-item__label) {
  font-size: 12px;
  color: #6b7280;
}

.form-full {
  grid-column: 1 / -1;
}

.w-full {
  width: 100%;
}

.actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
  margin-top: 16px;
}

.msg {
  margin-top: 12px;
  font-size: 13px;
  padding: 8px 12px;
  border-radius: 6px;
}

.msg.ok {
  background: #dcfce7;
  color: #166534;
}

.msg.err {
  background: #fee2e2;
  color: #b91c1c;
}
</style>
