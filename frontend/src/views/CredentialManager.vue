<template>
  <div class="page-container">
    <div class="page-header">
      <div class="cm-header-left">
        <h1>连接凭证安全管理</h1>
        <p>管理数据源连接凭证，支持密码/密钥/证书的统一维护、格式校验、过期检测与渐进式发布。</p>
      </div>
      <div class="cm-header-right">
        <el-button :loading="loading" @click="loadAll">
          <el-icon><Refresh /></el-icon>
          {{ loading ? '加载中…' : '刷新' }}
        </el-button>
        <el-button type="success" :loading="healthLoading" @click="runHealthCheck">
          <el-icon><CircleCheck /></el-icon>
          健康检查
        </el-button>
      </div>
    </div>

    <div class="cm-security-bar" v-if="securityContext">
      <div class="cm-security-info">
        <span class="cm-security-label">当前安全上下文：</span>
        <el-tag size="small" :type="securityContext.role === 'admin' ? 'danger' : securityContext.role === 'developer' ? 'warning' : 'info'" effect="dark">
          {{ securityContext.role || '-' }}
        </el-tag>
        <span class="cm-security-user">{{ securityContext.username || '-' }}</span>
        <span class="cm-security-hint" v-if="securityContext.approval_mode">审批模式已开启 — 修改凭证需审批生效</span>
        <span class="cm-security-hint cm-security-hint--direct" v-else>直连模式 — 修改凭证立即生效</span>
      </div>
    </div>

    <div v-if="loadError" class="cm-error-banner">
      <el-icon><WarningFilled /></el-icon>
      <span>{{ loadError }}</span>
      <el-button link type="primary" size="small" @click="loadAll">重试</el-button>
    </div>

    <div class="cm-stats-row" v-if="stats">
      <div class="cm-stat-card">
        <div class="cm-stat-num">{{ stats.total }}</div>
        <div class="cm-stat-label">数据源总数</div>
      </div>
      <div class="cm-stat-card cm-stat-card--healthy">
        <div class="cm-stat-num">{{ stats.healthy }}</div>
        <div class="cm-stat-label">凭证健康</div>
      </div>
      <div class="cm-stat-card cm-stat-card--warning">
        <div class="cm-stat-num">{{ stats.expiring }}</div>
        <div class="cm-stat-label">即将过期</div>
      </div>
      <div class="cm-stat-card cm-stat-card--danger">
        <div class="cm-stat-num">{{ stats.expired }}</div>
        <div class="cm-stat-label">已过期/未配置</div>
      </div>
    </div>

    <div class="cm-table-card">
      <div class="cm-table-toolbar">
        <el-input
          v-model="search"
          placeholder="搜索数据源名称或主机地址"
          clearable
          class="cm-search-input"
          @input="onSearchInput"
          @clear="onSearchInput"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="credentialFilter" placeholder="凭证状态" clearable class="cm-filter-select" @change="onSearchInput">
          <el-option label="全部" value="" />
          <el-option label="凭证健康" value="healthy" />
          <el-option label="即将过期(30天)" value="expiring" />
          <el-option label="已过期" value="expired" />
          <el-option label="未配置" value="unconfigured" />
        </el-select>
        <el-select v-model="typeFilter" placeholder="数据源类型" clearable class="cm-filter-select" @change="onSearchInput">
          <el-option v-for="t in TYPE_OPTIONS" :key="t.value" :label="t.label" :value="t.value" />
        </el-select>
      </div>

      <el-table
        v-loading="loading"
        :data="filteredList"
        stripe
        class="cm-table"
        row-class-name="cm-row"
        empty-text="暂无数据源"
        @row-click="onRowClick"
      >
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="数据源名称" min-width="150">
          <template #default="{ row }">
            <span class="cm-ds-name">{{ row.name }}</span>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="110">
          <template #default="{ row }">
            <el-tag size="small" type="info" effect="plain">{{ row.type || '-' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="主机地址" min-width="160">
          <template #default="{ row }">
            <code class="cm-host-text">{{ row.host }}:{{ row.port }}</code>
          </template>
        </el-table-column>
        <el-table-column label="密码凭证" width="100" align="center">
          <template #default="{ row }">
            <StatusTag :status="getPasswordStatus(row)" />
          </template>
        </el-table-column>
        <el-table-column label="密钥凭证" width="100" align="center">
          <template #default="{ row }">
            <StatusTag :status="getKeyStatus(row)" />
          </template>
        </el-table-column>
        <el-table-column label="证书凭证" width="100" align="center">
          <template #default="{ row }">
            <StatusTag :status="getCertStatus(row)" />
          </template>
        </el-table-column>
        <el-table-column label="最近更新" width="150">
          <template #default="{ row }">
            {{ formatDateTime(row.credential_updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click.stop="openEdit(row)">
              <el-icon><Edit /></el-icon> 更新凭证
            </el-button>
            <el-button link type="primary" size="small" @click.stop="handleTest(row)">
              <el-icon><Connection /></el-icon> 测试
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <div class="cm-health-card" v-if="healthResult">
      <div class="cm-health-head">
        <h3>健康检查结果</h3>
        <el-tag :type="healthResult.all_healthy ? 'success' : 'warning'" size="small">
          {{ healthResult.all_healthy ? '全部健康' : '存在异常' }}
        </el-tag>
        <span class="cm-health-time">检测时间：{{ healthResult.checked_at || '-' }}</span>
      </div>
      <div class="cm-health-grid" v-if="healthResult.sources && healthResult.sources.length">
        <div
          v-for="h in healthResult.sources"
          :key="h.source_id"
          :class="['cm-health-item', h.status]"
        >
          <div class="cm-health-item-name">{{ h.name || `#${h.source_id}` }}</div>
          <StatusTag :status="h.status" />
        </div>
      </div>
      <div v-else class="cm-empty">暂无健康检查详情</div>
    </div>

    <el-dialog
      v-model="editDialogVisible"
      :title="`更新凭证 — ${editTarget?.name || ''}`"
      width="640px"
      :close-on-click-modal="false"
      destroy-on-close
    >
      <div v-if="editTarget" class="cm-edit-body">
        <div class="cm-edit-info">
          <div class="cm-edit-info-item"><label>数据源</label><b>{{ editTarget.name }}</b></div>
          <div class="cm-edit-info-item"><label>类型</label><el-tag size="small">{{ editTarget.type }}</el-tag></div>
          <div class="cm-edit-info-item"><label>主机</label><code>{{ editTarget.host }}:{{ editTarget.port }}</code></div>
        </div>

        <el-divider />

        <el-form
          ref="formRef"
          :model="form"
          :rules="formRules"
          label-width="110px"
          label-position="right"
          class="cm-edit-form"
        >
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="form.password"
              type="password"
              show-password
              placeholder="留空表示不修改密码"
              maxlength="128"
            />
          </el-form-item>

          <el-form-item label="密钥" prop="key">
            <el-input
              v-model="form.key"
              type="textarea"
              :rows="3"
              placeholder="输入 SSH 密钥或 API Key 内容，留空表示不修改"
            />
          </el-form-item>

          <el-form-item label="证书" prop="certificate">
            <el-input
              v-model="form.certificate"
              type="textarea"
              :rows="3"
              placeholder="输入证书内容（PEM 格式），留空表示不修改"
            />
          </el-form-item>

          <el-form-item label="生效时间" prop="effective_time">
            <el-date-picker
              v-model="form.effective_time"
              type="datetime"
              placeholder="选择生效时间（默认立即生效）"
              format="YYYY-MM-DD HH:mm:ss"
              value-format="YYYY-MM-DD HH:mm:ss"
              style="width:100%"
            />
          </el-form-item>

          <el-form-item label="过期时间" prop="expire_time">
            <el-date-picker
              v-model="form.expire_time"
              type="datetime"
              placeholder="选择凭证过期时间"
              format="YYYY-MM-DD HH:mm:ss"
              value-format="YYYY-MM-DD HH:mm:ss"
              style="width:100%"
            />
          </el-form-item>

          <el-form-item label="渐进式发布">
            <el-switch
              v-model="form.gradual_rollout"
              active-text="开启"
              inactive-text="关闭"
            />
            <span class="cm-form-hint">开启后新凭证逐步替换旧凭证，降低风险</span>
          </el-form-item>
        </el-form>

        <el-divider />

        <div class="cm-risk-section" v-if="affectedSyncTasks.length">
          <h4>
            <el-icon><Warning /></el-icon>
            受影响的同步任务 ({{ affectedSyncTasks.length }})
          </h4>
          <div class="cm-affected-list">
            <div v-for="task in affectedSyncTasks" :key="task.id" class="cm-affected-item">
              <span class="cm-affected-name">{{ task.name }}</span>
              <el-tag size="small" :type="task.status === 'enabled' ? 'success' : 'info'" effect="plain">
                {{ task.status === 'enabled' ? '运行中' : task.status }}
              </el-tag>
            </div>
          </div>
        </div>

        <div v-if="riskWarnings.length" class="cm-risk-warnings">
          <h4><el-icon><WarningFilled /></el-icon> 风险提示</h4>
          <ul class="cm-warning-list">
            <li v-for="(w, i) in riskWarnings" :key="i">{{ w }}</li>
          </ul>
        </div>

        <div v-if="certCheckError" class="cm-cert-error">
          <el-icon><CircleCloseFilled /></el-icon>
          {{ certCheckError }}
        </div>

        <div v-if="approvalNote" class="cm-approval-note">
          <el-icon><InfoFilled /></el-icon>
          {{ approvalNote }}
        </div>
      </div>

      <template #footer>
        <div class="cm-dialog-footer">
          <el-button @click="editDialogVisible = false">取消</el-button>
          <el-button
            type="primary"
            :loading="saving"
            :disabled="!!certCheckError"
            @click="handleSave"
          >
            {{ saving ? '保存中…' : (securityContext?.approval_mode ? '提交审批' : '加密保存') }}
          </el-button>
        </div>
      </template>
    </el-dialog>

    <el-dialog
      v-model="testDialogVisible"
      title="连接测试结果"
      width="500px"
      :close-on-click-modal="false"
    >
      <div v-if="testResult" class="cm-test-result">
        <div :class="['cm-test-status', testResult.ok ? 'cm-test-ok' : 'cm-test-fail']">
          <el-icon :size="18"><component :is="testResult.ok ? 'CircleCheckFilled' : 'CircleCloseFilled'" /></el-icon>
          <span>{{ testResult.ok ? '连接成功' : '连接失败' }}</span>
        </div>
        <div v-if="testResult.detail" class="cm-test-detail">
          <pre>{{ JSON.stringify(testResult.detail, null, 2) }}</pre>
        </div>
      </div>
      <template #footer>
        <el-button @click="testDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Search, Plus, Refresh, Edit, Connection,
  CircleCheck, Warning, WarningFilled, CircleCloseFilled, InfoFilled
} from '@element-plus/icons-vue'
import { dataSourceService, securityService } from '@/services'
import { formatDateTime } from '@/utils/format'
import { debounce } from '@/utils'
import { TYPE_OPTIONS } from '@/constants/datasource'
import { useAuthStore } from '@/stores/auth'
import StatusTag from '@/components/datasource/StatusTag.vue'

const auth = useAuthStore()

const list = ref([])
const loading = ref(false)
const loadError = ref('')
const search = ref('')
const credentialFilter = ref('')
const typeFilter = ref('')
const securityContext = ref(null)

const healthLoading = ref(false)
const healthResult = ref(null)

const editDialogVisible = ref(false)
const editTarget = ref(null)
const saving = ref(false)
const formRef = ref(null)

const testDialogVisible = ref(false)
const testResult = ref(null)

const affectedSyncTasks = ref([])
const riskWarnings = ref([])
const certCheckError = ref('')
const approvalNote = ref('')

const form = reactive({
  password: '',
  key: '',
  certificate: '',
  effective_time: '',
  expire_time: '',
  gradual_rollout: false,
})

const formRules = {
  certificate: [
    {
      validator: (_rule, value, callback) => {
        if (!value || !value.trim()) return callback()
        const pemHeaderIdx = value.indexOf('-----BEGIN CERTIFICATE-----')
        const pemFooterIdx = value.indexOf('-----END CERTIFICATE-----')
        if (pemHeaderIdx === -1 || pemFooterIdx === -1) {
          return callback(new Error('证书格式错误：缺少 BEGIN/END CERTIFICATE 标记'))
        }
        if (pemFooterIdx <= pemHeaderIdx) {
          return callback(new Error('证书格式错误：标记顺序异常'))
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
  key: [
    {
      validator: (_rule, value, callback) => {
        if (!value || !value.trim()) return callback()
        const hasHeader = value.includes('-----BEGIN') && value.includes('PRIVATE KEY-----')
        const hasApiKey = value.length >= 20 && !value.includes('\n') && /^[A-Za-z0-9_\-+=/.]+$/.test(value.trim())
        if (!hasHeader && !hasApiKey) {
          return callback(new Error('密钥格式错误：需为 PEM 格式私钥或有效的 API Key'))
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
  expire_time: [
    {
      validator: (_rule, value, callback) => {
        if (!value) return callback()
        if (new Date(value) <= new Date()) {
          return callback(new Error('过期时间必须晚于当前时间'))
        }
        callback()
      },
      trigger: 'change',
    },
  ],
}

const filteredList = computed(() => {
  let items = list.value
  if (search.value) {
    const kw = search.value.toLowerCase()
    items = items.filter(
      (s) =>
        (s.name && s.name.toLowerCase().includes(kw)) ||
        (s.host && s.host.toLowerCase().includes(kw))
    )
  }
  if (typeFilter.value) {
    items = items.filter((s) => s.type === typeFilter.value)
  }
  if (credentialFilter.value) {
    items = items.filter((s) => getCredentialHealth(s) === credentialFilter.value)
  }
  return items
})

const stats = computed(() => {
  if (!list.value.length) return null
  const total = list.value.length
  let healthy = 0
  let expiring = 0
  let expired = 0
  for (const s of list.value) {
    const h = getCredentialHealth(s)
    if (h === 'healthy') healthy++
    else if (h === 'expiring') expiring++
    else expired++
  }
  return { total, healthy, expiring, expired }
})

function getCredentialHealth(source) {
  const hasPassword = source.has_password ?? !!source.password_updated_at
  const hasKey = source.has_key ?? !!source.key_updated_at
  const hasCert = source.has_cert ?? !!source.cert_updated_at

  if (!hasPassword && !hasKey && !hasCert) return 'unconfigured'

  const certExpiry = source.cert_expires_at ? new Date(source.cert_expires_at) : null
  const now = new Date()
  const thirtyDays = now.getTime() + 30 * 24 * 60 * 60 * 1000

  if (certExpiry && certExpiry <= now) return 'expired'
  if (certExpiry && certExpiry.getTime() <= thirtyDays) return 'expiring'

  return 'healthy'
}

function getPasswordStatus(source) {
  const hasPassword = source.has_password ?? !!source.password_updated_at
  return hasPassword ? 'healthy' : 'unknown'
}

function getKeyStatus(source) {
  const hasKey = source.has_key ?? !!source.key_updated_at
  return hasKey ? 'healthy' : 'unknown'
}

function getCertStatus(source) {
  const hasCert = source.has_cert ?? !!source.cert_updated_at
  if (!hasCert) return 'unknown'
  const certExpiry = source.cert_expires_at ? new Date(source.cert_expires_at) : null
  if (!certExpiry) return 'healthy'
  if (certExpiry <= new Date()) return 'abnormal'
  const thirtyDays = new Date().getTime() + 30 * 24 * 60 * 60 * 1000
  if (certExpiry.getTime() <= thirtyDays) return 'abnormal'
  return 'healthy'
}

async function loadSecurityContext() {
  try {
    securityContext.value = await securityService.me()
  } catch (e) {
    securityContext.value = null
  }
}

async function loadAll() {
  loading.value = true
  loadError.value = ''
  try {
    const res = await dataSourceService.list({ page: 1, page_size: 200 })
    list.value = res?.items || res?.data || []
  } catch (e) {
    loadError.value = e?.message || '加载数据源列表失败'
    list.value = []
  } finally {
    loading.value = false
  }
}

async function runHealthCheck() {
  healthLoading.value = true
  try {
    healthResult.value = await dataSourceService.healthCheck()
    ElMessage.success('健康检查完成')
  } catch (e) {
    ElMessage.error(e?.message || '健康检查失败')
    healthResult.value = null
  } finally {
    healthLoading.value = false
  }
}

function onRowClick(row) {
  editTarget.value = { ...row }
}

const onSearchInput = debounce(() => {}, 200)

function checkCertificate(raw) {
  if (!raw || !raw.trim()) {
    certCheckError.value = ''
    return true
  }
  const pemHeaderIdx = raw.indexOf('-----BEGIN CERTIFICATE-----')
  const pemFooterIdx = raw.indexOf('-----END CERTIFICATE-----')
  if (pemHeaderIdx === -1 || pemFooterIdx === -1 || pemFooterIdx <= pemHeaderIdx) {
    certCheckError.value = '证书格式校验失败：缺少有效的 BEGIN/END CERTIFICATE 标记，请检查 PEM 格式。'
    return false
  }
  const pemBody = raw.substring(pemHeaderIdx + 28, pemFooterIdx).replace(/\s/g, '')
  try {
    const decoded = atob(pemBody)
    let expiryFound = false
    const now = new Date()
    for (const line of decoded.split('\n')) {
      const trimmed = line.trim()
      if (!trimmed) continue
      if (trimmed.startsWith('Not After') || trimmed.startsWith('Validity')) {
        expiryFound = true
      }
      if (trimmed.includes('UTCTIME') || trimmed.includes('GENERALIZEDTIME')) {
        const dateMatch = trimmed.match(/(\d{6,14})Z?/)
        if (dateMatch) {
          const dateStr = dateMatch[1]
          let year, month, day, hour, minute, second
          if (dateStr.length === 14) {
            year = parseInt(dateStr.substring(0, 4))
            month = parseInt(dateStr.substring(4, 6)) - 1
            day = parseInt(dateStr.substring(6, 8))
            hour = parseInt(dateStr.substring(8, 10))
            minute = parseInt(dateStr.substring(10, 12))
            second = parseInt(dateStr.substring(12, 14))
          } else if (dateStr.length === 12) {
            year = 2000 + parseInt(dateStr.substring(0, 2))
            month = parseInt(dateStr.substring(2, 4)) - 1
            day = parseInt(dateStr.substring(4, 6))
            hour = parseInt(dateStr.substring(6, 8))
            minute = parseInt(dateStr.substring(8, 10))
            second = parseInt(dateStr.substring(10, 12))
          } else {
            continue
          }
          const expiryDate = new Date(year, month, day, hour, minute, second)
          if (expiryDate <= now) {
            certCheckError.value = '证书已过期，提交被阻止。请使用有效的证书文件。'
            return false
          }
        }
      }
    }
    if (!expiryFound && decoded.length < 50) {
      certCheckError.value = '证书内容异常，无法识别有效期信息，提交被阻止。'
      return false
    }
  } catch {
    certCheckError.value = '证书 Base64 解码失败，请确认证书内容完整有效。'
    return false
  }
  certCheckError.value = ''
  return true
}

function openEdit(row) {
  editTarget.value = { ...row }
  form.password = ''
  form.key = ''
  form.certificate = ''
  form.effective_time = ''
  form.expire_time = ''
  form.gradual_rollout = false
  certCheckError.value = ''
  riskWarnings.value = []
  affectedSyncTasks.value = (row.sync_tasks || row.affected_tasks || []).map((t) => ({
    id: t.id || t.task_id,
    name: t.name || t.task_name,
    status: t.status || 'unknown',
  }))

  if (affectedSyncTasks.value.length > 0) {
    riskWarnings.value.push(
      `该数据源关联了 ${affectedSyncTasks.value.length} 个同步任务，修改凭证可能导致同步中断。建议在业务低峰期操作。`
    )
  }
  if (affectedSyncTasks.value.some((t) => t.status === 'enabled')) {
    riskWarnings.value.push(
      '存在正在运行的同步任务，修改凭证将触发任务重连，可能导致短暂失败。'
    )
  }
  const certExpiry = row.cert_expires_at ? new Date(row.cert_expires_at) : null
  if (certExpiry && certExpiry <= new Date()) {
    riskWarnings.value.push('当前证书已过期，请务必更新为有效证书。')
  }
  const thirtyDays = new Date().getTime() + 30 * 24 * 60 * 60 * 1000
  if (certExpiry && certExpiry.getTime() <= thirtyDays && certExpiry > new Date()) {
    riskWarnings.value.push(
      `当前证书将于 ${formatDateTime(row.cert_expires_at)} 过期（30天内），建议立即更新。`
    )
  }

  if (securityContext.value?.approval_mode) {
    approvalNote.value =
      '当前系统处于审批模式，提交后需管理员审批方可生效。旧凭证在审批期间仍然有效。'
  } else {
    approvalNote.value = ''
  }

  editDialogVisible.value = true
}

async function handleSave() {
  if (!editTarget.value) return

  try {
    await formRef.value.validate()
  } catch {
    ElMessage.warning('请完善表单信息')
    return
  }

  if (form.certificate && form.certificate.trim()) {
    if (!checkCertificate(form.certificate)) {
      return
    }
  }

  if (
    !form.password.trim() &&
    !form.key.trim() &&
    !form.certificate.trim()
  ) {
    ElMessage.warning('请至少填写一种凭证（密码/密钥/证书）')
    return
  }

  saving.value = true
  try {
    const payload = {
      id: editTarget.value.id || editTarget.value.source_id,
      password: form.password || undefined,
      key: form.key || undefined,
      certificate: form.certificate || undefined,
      effective_time: form.effective_time || undefined,
      expire_time: form.expire_time || undefined,
      gradual_rollout: form.gradual_rollout,
      keep_old_credential: true,
      encrypted_storage: true,
    }
    Object.keys(payload).forEach((k) => {
      if (payload[k] === undefined) delete payload[k]
    })

    await dataSourceService.update(payload.id, payload)

    const modeNote = securityContext.value?.approval_mode ? '，等待审批生效' : '，已加密存储，旧凭证已保留用于回滚'
    ElMessage.success(`凭证已提交${modeNote}`)
    editDialogVisible.value = false
    await loadAll()
  } catch (e) {
    ElMessage.error(e?.message || '保存失败')
  } finally {
    saving.value = false
  }
}

async function handleTest(row) {
  try {
    const res = await dataSourceService.testConnection(row.id || row.source_id)
    testResult.value = { ok: true, detail: res }
  } catch (e) {
    testResult.value = {
      ok: false,
      detail: { error: e?.message || '测试失败', detail: e?.response?.data || null },
    }
  }
  testDialogVisible.value = true
}

onMounted(async () => {
  await Promise.all([loadSecurityContext(), loadAll()])
})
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
  margin-bottom: 12px;
}

.page-header-left h1 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 4px;
}

.page-header p {
  font-size: 12px;
  color: #6b7280;
  margin: 0;
}

.cm-security-bar {
  background: #ffffff;
  border-radius: 6px;
  padding: 10px 16px;
  margin-bottom: 12px;
  border: 1px solid #e5e7eb;
  border-left: 3px solid #1677FF;
}

.cm-security-info {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.cm-security-label {
  color: #6B7280;
  font-weight: 500;
}

.cm-security-user {
  color: #1F2937;
  font-weight: 500;
}

.cm-security-hint {
  color: #F59E0B;
  font-size: 12px;
  margin-left: 12px;
}

.cm-security-hint--direct {
  color: #10B981;
}

.cm-error-banner {
  background: #FEF2F2;
  color: #B91C1C;
  padding: 8px 16px;
  border-radius: 6px;
  margin-bottom: 12px;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.cm-stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin-bottom: 12px;
}

.cm-stat-card {
  background: #ffffff;
  border-radius: 6px;
  padding: 12px;
  border: 1px solid #e5e7eb;
  text-align: center;
}

.cm-stat-num {
  font-size: 22px;
  font-weight: 700;
  color: #1F2937;
}

.cm-stat-label {
  font-size: 12px;
  color: #6B7280;
  margin-top: 4px;
}

.cm-stat-card--healthy .cm-stat-num { color: #10B981; }
.cm-stat-card--warning .cm-stat-num { color: #F59E0B; }
.cm-stat-card--danger .cm-stat-num { color: #EF4444; }

.cm-table-card {
  background: #ffffff;
  border-radius: 6px;
  padding: 12px;
  border: 1px solid #e5e7eb;
  margin-bottom: 12px;
}

.cm-table-toolbar {
  display: flex;
  gap: 12px;
  align-items: center;
  flex-wrap: wrap;
  margin-bottom: 12px;
}

.cm-search-input {
  width: 280px;
  flex-shrink: 0;
}

.cm-filter-select {
  width: 180px;
  flex-shrink: 0;
}

.cm-table {
  border-radius: 6px;
  overflow: hidden;
}

.cm-ds-name {
  font-weight: 500;
  color: #1F2937;
}

.cm-host-text {
  font-size: 12px;
  background: #F3F4F6;
  padding: 2px 6px;
  border-radius: 4px;
  color: #374151;
}

.cm-row {
  cursor: pointer;
}

.cm-health-card {
  background: #ffffff;
  border-radius: 6px;
  padding: 12px;
  border: 1px solid #e5e7eb;
  margin-bottom: 12px;
}

.cm-health-head {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.cm-health-head h3 {
  font-size: 15px;
  font-weight: 600;
  color: #1F2937;
  margin: 0;
}

.cm-health-time {
  font-size: 12px;
  color: #9CA3AF;
  margin-left: auto;
}

.cm-health-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 8px;
}

.cm-health-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 12px;
  border-radius: 6px;
  background: #F9FAFB;
  font-size: 13px;
}

.cm-health-item-name {
  font-weight: 500;
  color: #1F2937;
}

.cm-empty {
  color: #9CA3AF;
  font-size: 13px;
  padding: 16px 0;
  text-align: center;
}

.cm-edit-body {
  max-height: 60vh;
  overflow-y: auto;
  padding-right: 4px;
}

.cm-edit-info {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
}

.cm-edit-info-item label {
  display: block;
  font-size: 11px;
  color: #6B7280;
  margin-bottom: 2px;
}

.cm-edit-info-item b {
  font-size: 14px;
  font-weight: 600;
  color: #1F2937;
}

.cm-edit-info-item code {
  font-size: 12px;
  background: #F3F4F6;
  padding: 2px 6px;
  border-radius: 4px;
  color: #374151;
}

.cm-edit-form {
  margin-top: 8px;
}

.cm-form-hint {
  font-size: 12px;
  color: #9CA3AF;
  margin-left: 8px;
}

.cm-risk-section {
  background: #FFFBEB;
  border: 1px solid #FDE68A;
  border-radius: 6px;
  padding: 12px;
  margin-bottom: 12px;
}

.cm-risk-section h4 {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: #92400E;
  margin: 0 0 8px 0;
}

.cm-affected-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.cm-affected-item {
  display: flex;
  align-items: center;
  gap: 6px;
  background: #FFFFFF;
  border-radius: 4px;
  padding: 4px 10px;
  font-size: 12px;
}

.cm-affected-name {
  font-weight: 500;
  color: #1F2937;
}

.cm-risk-warnings {
  background: #FEF2F2;
  border: 1px solid #FECACA;
  border-radius: 6px;
  padding: 12px;
  margin-bottom: 12px;
}

.cm-risk-warnings h4 {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: #B91C1C;
  margin: 0 0 8px 0;
}

.cm-warning-list {
  margin: 0;
  padding: 0 0 0 18px;
}

.cm-warning-list li {
  font-size: 12px;
  color: #991B1B;
  margin: 3px 0;
}

.cm-cert-error {
  background: #FEF2F2;
  border: 1px solid #FECACA;
  border-radius: 6px;
  padding: 10px 14px;
  margin-bottom: 12px;
  font-size: 13px;
  color: #B91C1C;
  display: flex;
  align-items: center;
  gap: 8px;
}

.cm-approval-note {
  background: #EFF6FF;
  border: 1px solid #BFDBFE;
  border-radius: 6px;
  padding: 10px 14px;
  font-size: 12px;
  color: #1E40AF;
  display: flex;
  align-items: center;
  gap: 8px;
}

.cm-dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.cm-test-result {
  padding: 8px 0;
}

.cm-test-status {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 600;
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 12px;
}

.cm-test-ok {
  background: #DCFCE7;
  color: #166534;
}

.cm-test-fail {
  background: #FEE2E2;
  color: #B91C1C;
}

.cm-test-detail pre {
  background: #0F172A;
  color: #E2E8F0;
  padding: 12px;
  border-radius: 6px;
  font-size: 12px;
  overflow: auto;
  max-height: 280px;
  margin: 0;
}

@media (max-width: 768px) {
  .cm-stats-row {
    grid-template-columns: repeat(2, 1fr);
  }

  .cm-search-input {
    width: 100%;
  }

  .cm-filter-select {
    width: 140px;
  }

  .page-header {
    flex-direction: column;
  }

  .cm-header-right {
    width: 100%;
    justify-content: flex-end;
  }
}
</style>
