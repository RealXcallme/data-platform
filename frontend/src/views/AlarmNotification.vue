<template>
  <div class="page-container">
    <div class="page-header">
      <h1>告警通知集成配置</h1>
      <p>配置通知渠道并测试连通性，所有发送记录可在下方查看。</p>
    </div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">新增通知渠道</span>
      </template>
      <el-form :model="form" label-width="auto" label-position="top" class="form-grid">
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="例：核心任务告警-邮件" />
        </el-form-item>
        <el-form-item label="渠道类型">
          <el-select v-model="form.channel_type" class="w-full">
            <el-option label="邮件" value="email" />
            <el-option label="钉钉 Webhook" value="dingtalk" />
            <el-option label="企业微信 Webhook" value="wechat" />
            <el-option label="通用 Webhook" value="webhook" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="form.channel_type !== 'email'" label="Webhook URL">
          <el-input v-model="form.webhook_url" placeholder="https://..." />
        </el-form-item>
        <el-form-item v-else label="发件人 (可选)">
          <el-input v-model="form.from" placeholder="noreply@example.com" />
        </el-form-item>
        <el-form-item label="说明">
          <el-input v-model="form.description" />
        </el-form-item>
      </el-form>
      <div class="actions">
        <el-button type="primary" :loading="creating" @click="createChannel">
          {{ creating ? '保存中…' : '保存' }}
        </el-button>
      </div>
      <div v-if="createMsg" :class="['msg', createOk ? 'ok' : 'err']">{{ createMsg }}</div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">已配置渠道</span>
          <div class="card-head-actions">
            <el-button size="small" @click="openManualSend()">手动发送测试</el-button>
            <el-button size="small" @click="loadChannels">刷新</el-button>
          </div>
        </div>
      </template>
      <div v-if="!channels.length && !loadingChannels" class="empty">暂无渠道</div>
      <table v-else class="data-table clickable">
        <thead>
          <tr><th>ID</th><th>名称</th><th>类型</th><th>状态</th><th>创建时间</th><th>操作</th></tr>
        </thead>
        <tbody>
          <tr v-for="c in channels" :key="c.id" @click="openDetail(c)" class="clickable-row">
            <td>#{{ c.id }}</td>
            <td>
              <span class="channel-name">{{ c.name }}</span>
              <span class="channel-desc" v-if="c.description">{{ c.description }}</span>
            </td>
            <td>
              <el-tag size="small" :type="channelTypeTag(c.channel_type)">{{ channelTypeLabel(c.channel_type) }}</el-tag>
            </td>
            <td>
              <el-tag size="small" :type="c.status === 'enabled' ? 'success' : c.status === 'disabled' ? 'danger' : 'warning'">
                {{ c.status === 'enabled' ? '已启用' : c.status === 'disabled' ? '已禁用' : c.status }}
              </el-tag>
            </td>
            <td>{{ c.created_at }}</td>
            <td>
              <el-button link type="primary" size="small" @click.stop="openTest(c)">测试连通性</el-button>
              <el-button link type="primary" size="small" @click.stop="openManualSend(c)">手动发送</el-button>
              <el-button link type="danger" size="small" @click.stop="deleteChannel(c)">删除</el-button>
            </td>
          </tr>
        </tbody>
      </table>
    </el-card>

    <el-card v-if="testTarget" shadow="never" class="section-card">
      <template #header>
        <span class="card-title">测试连通性 — {{ testTarget.name }}</span>
      </template>
      <el-form :model="testForm" label-width="auto" label-position="top" class="form-grid">
        <el-form-item label="收件人 (邮箱地址或为空)">
          <el-input v-model="testForm.recipient" />
        </el-form-item>
        <el-form-item label="主题">
          <el-input v-model="testForm.subject" />
        </el-form-item>
        <el-form-item label="内容" class="form-full">
          <el-input v-model="testForm.content" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <div class="actions">
        <el-button @click="testTarget = null">取消</el-button>
        <el-button type="primary" :loading="testing" @click="doTest">
          {{ testing ? '发送中…' : '发送' }}
        </el-button>
      </div>
      <div v-if="testMsg" :class="['msg', testOk ? 'ok' : 'err']">{{ testMsg }}</div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <span class="card-title">最近发送记录</span>
          <el-button size="small" @click="loadRecords">刷新</el-button>
        </div>
      </template>
      <div v-if="!records.length && !loadingRecords" class="empty">暂无记录</div>
      <table v-else class="data-table">
        <thead>
          <tr><th>ID</th><th>渠道</th><th>类型</th><th>收件人</th><th>主题</th><th>状态</th><th>时间</th></tr>
        </thead>
        <tbody>
          <tr v-for="r in records" :key="r.id">
            <td>#{{ r.id }}</td>
            <td>#{{ r.channel || '-' }}</td>
            <td>{{ r.channel_type }}</td>
            <td>{{ r.recipient || '-' }}</td>
            <td>{{ r.subject || '-' }}</td>
            <td>
              <el-tag size="small" :type="r.status === 'sent' ? 'success' : r.status === 'failed' ? 'danger' : 'warning'">
                {{ r.status === 'sent' ? '已发送' : r.status === 'failed' ? '失败' : r.status }}
              </el-tag>
            </td>
            <td>{{ r.sent_at || r.created_at }}</td>
          </tr>
        </tbody>
      </table>
    </el-card>

    <el-drawer
      v-model="drawerVisible"
      :title="drawerTitle"
      size="520px"
      :close-on-click-modal="true"
      @closed="onDrawerClosed"
    >
      <template v-if="drawerChannel">
        <div v-if="!drawerEditing" class="drawer-body">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="ID">#{{ drawerChannel.id }}</el-descriptions-item>
            <el-descriptions-item label="名称">{{ drawerChannel.name }}</el-descriptions-item>
            <el-descriptions-item label="渠道类型">
              <el-tag size="small" :type="channelTypeTag(drawerChannel.channel_type)">
                {{ channelTypeLabel(drawerChannel.channel_type) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag size="small" :type="drawerChannel.status === 'enabled' ? 'success' : drawerChannel.status === 'disabled' ? 'danger' : 'warning'">
                {{ drawerChannel.status === 'enabled' ? '已启用' : drawerChannel.status === 'disabled' ? '已禁用' : drawerChannel.status }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="说明">{{ drawerChannel.description || '-' }}</el-descriptions-item>
            <el-descriptions-item label="配置">
              <pre class="config-json">{{ formatJson(drawerChannel.config) }}</pre>
            </el-descriptions-item>
            <el-descriptions-item label="创建时间">{{ drawerChannel.created_at || '-' }}</el-descriptions-item>
            <el-descriptions-item label="更新时间">{{ drawerChannel.updated_at || '-' }}</el-descriptions-item>
          </el-descriptions>

          <div class="drawer-actions">
            <el-button type="primary" @click="enterEditMode">编辑</el-button>
            <el-button @click="openManualSend(drawerChannel)">手动发送测试</el-button>
            <el-button @click="openTest(drawerChannel)">测试连通性</el-button>
          </div>
        </div>

        <div v-else class="drawer-body">
          <el-form :model="drawerEditForm" label-width="80px" label-position="left">
            <el-form-item label="名称">
              <el-input v-model="drawerEditForm.name" placeholder="渠道名称" />
            </el-form-item>
            <el-form-item label="说明">
              <el-input v-model="drawerEditForm.description" placeholder="渠道说明" />
            </el-form-item>
            <el-form-item label="配置">
              <el-input
                v-model="drawerEditForm.configStr"
                type="textarea"
                :rows="6"
                placeholder="JSON 格式配置"
              />
            </el-form-item>
          </el-form>
          <div class="drawer-actions">
            <el-button @click="cancelEditMode">取消</el-button>
            <el-button type="primary" :loading="updatingChannel" @click="doUpdateChannel">保存</el-button>
          </div>
          <div v-if="updateMsg" :class="['msg', updateOk ? 'ok' : 'err']">{{ updateMsg }}</div>
        </div>

        <div class="drawer-history">
          <div class="drawer-history-header">
            <h4>该渠道发送记录</h4>
            <el-button size="small" text @click="loadChannelRecords(drawerChannel.id)">刷新</el-button>
          </div>
          <div v-if="!channelRecords.length && !loadingChannelRecords" class="empty">暂无记录</div>
          <table v-else class="data-table data-table-sm">
            <thead>
              <tr><th>ID</th><th>收件人</th><th>主题</th><th>状态</th><th>时间</th></tr>
            </thead>
            <tbody>
              <tr v-for="r in channelRecords" :key="r.id">
                <td>#{{ r.id }}</td>
                <td>{{ r.recipient || '-' }}</td>
                <td>{{ r.subject || '-' }}</td>
                <td>
                  <el-tag size="small" :type="r.status === 'sent' ? 'success' : r.status === 'failed' ? 'danger' : 'warning'">
                    {{ r.status === 'sent' ? '已发送' : r.status === 'failed' ? '失败' : r.status }}
                  </el-tag>
                </td>
                <td>{{ r.sent_at || r.created_at }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>

      <template v-else>
        <el-empty description="未选择渠道" />
      </template>
    </el-drawer>

    <el-dialog
      v-model="sendDialogVisible"
      title="手动发送测试"
      width="540px"
      :close-on-click-modal="false"
      @closed="onSendDialogClosed"
    >
      <el-form :model="sendForm" label-width="80px" label-position="left">
        <el-form-item label="通知渠道">
          <el-select v-model="sendForm.channel_id" placeholder="选择渠道" class="w-full">
            <el-option
              v-for="c in channels"
              :key="c.id"
              :label="`${c.name} (#${c.id})`"
              :value="c.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="收件人">
          <el-input v-model="sendForm.recipient" placeholder="邮箱地址，可选" />
        </el-form-item>
        <el-form-item label="主题">
          <el-input v-model="sendForm.subject" placeholder="通知主题" />
        </el-form-item>
        <el-form-item label="内容">
          <el-input
            v-model="sendForm.content"
            type="textarea"
            :rows="4"
            placeholder="通知内容"
          />
        </el-form-item>
      </el-form>
      <div v-if="sendMsg" :class="['msg', sendOk ? 'ok' : 'err']">{{ sendMsg }}</div>
      <template #footer>
        <el-button @click="sendDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="sending" @click="doSend">发送</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { notificationService } from '@/services'

const channels = ref([])
const records = ref([])
const loadingChannels = ref(false)
const loadingRecords = ref(false)
const creating = ref(false)
const testing = ref(false)
const createMsg = ref('')
const createOk = ref(false)
const testMsg = ref('')
const testOk = ref(false)
const testTarget = ref(null)

const form = reactive({
  name: '', channel_type: 'email', webhook_url: '', from: '', description: '',
})
const testForm = reactive({ recipient: '', subject: '[测试] 大数据协同管理软件', content: 'Hello from V1.0.' })

const drawerVisible = ref(false)
const drawerChannel = ref(null)
const drawerEditing = ref(false)
const drawerDetailLoading = ref(false)
const updatingChannel = ref(false)
const updateMsg = ref('')
const updateOk = ref(false)
const drawerEditForm = reactive({ name: '', description: '', configStr: '' })

const channelRecords = ref([])
const loadingChannelRecords = ref(false)

const sendDialogVisible = ref(false)
const sending = ref(false)
const sendMsg = ref('')
const sendOk = ref(false)
const sendForm = reactive({ channel_id: null, recipient: '', subject: '', content: '' })

const drawerTitle = ref('渠道详情')

function channelTypeLabel(type) {
  const map = { email: '邮件', dingtalk: '钉钉 Webhook', wechat: '企业微信 Webhook', webhook: '通用 Webhook' }
  return map[type] || type
}

function channelTypeTag(type) {
  const map = { email: '', dingtalk: 'warning', wechat: 'success', webhook: '' }
  return map[type] || ''
}

function formatJson(obj) {
  if (!obj) return '-'
  try {
    return typeof obj === 'string' ? JSON.stringify(JSON.parse(obj), null, 2) : JSON.stringify(obj, null, 2)
  } catch {
    return String(obj)
  }
}

async function loadChannels() {
  loadingChannels.value = true
  try {
    const res = await notificationService.listChannels({ page: 1, page_size: 50 })
    channels.value = res?.items || []
  } catch (e) { channels.value = [] } finally { loadingChannels.value = false }
}

async function loadRecords() {
  loadingRecords.value = true
  try {
    const res = await notificationService.listRecords({ page: 1, page_size: 50 })
    records.value = res?.items || []
  } catch (e) { records.value = [] } finally { loadingRecords.value = false }
}

async function createChannel() {
  if (!form.name.trim()) { createOk.value = false; createMsg.value = '请填写名称'; return }
  creating.value = true; createMsg.value = ''
  try {
    const config = {}
    if (form.channel_type === 'email') {
      if (form.from) config.from = form.from
    } else {
      if (!form.webhook_url) { createOk.value = false; createMsg.value = '请填写 Webhook URL'; creating.value = false; return }
      config.webhook_url = form.webhook_url
    }
    await notificationService.createChannel({
      name: form.name, channel_type: form.channel_type,
      description: form.description, config,
    })
    createOk.value = true; createMsg.value = '已创建'
    form.name = ''; form.webhook_url = ''; form.from = ''; form.description = ''
    await loadChannels()
  } catch (e) {
    createOk.value = false; createMsg.value = e?.message || '创建失败'
  } finally { creating.value = false }
}

async function deleteChannel(c) {
  if (!confirm(`确认删除渠道「${c.name}」？`)) return
  try {
    await notificationService.deleteChannel(c.id)
    await loadChannels()
  } catch (e) { alert(e?.message || '删除失败') }
}

function openTest(c) {
  testTarget.value = c; testMsg.value = ''
  testForm.recipient = ''
  testForm.subject = '[测试] 大数据协同管理软件'
  testForm.content = 'Hello from V1.0.'
}

async function doTest() {
  if (!testTarget.value) return
  testing.value = true; testMsg.value = ''
  try {
    const r = await notificationService.testChannel(testTarget.value.id, { ...testForm })
    testOk.value = r?.status === 'sent'
    testMsg.value = testOk.value ? '已发送（邮件 console backend 也视为成功）' : (`发送失败：${r?.error || '未知错误'}`)
    await loadRecords()
  } catch (e) {
    testOk.value = false; testMsg.value = e?.message || '请求失败'
  } finally { testing.value = false }
}

async function openDetail(c) {
  drawerChannel.value = null
  drawerEditing.value = false
  updateMsg.value = ''
  drawerVisible.value = true
  drawerDetailLoading.value = true
  try {
    const detail = await notificationService.getChannel(c.id)
    drawerChannel.value = { ...c, ...detail }
    drawerTitle.value = `渠道详情 — ${drawerChannel.value.name}`
    await loadChannelRecords(c.id)
  } catch (e) {
    drawerChannel.value = { ...c }
    drawerTitle.value = `渠道详情 — ${c.name}`
    updateOk.value = false
    updateMsg.value = e?.message || '加载详情失败'
  } finally {
    drawerDetailLoading.value = false
  }
}

function enterEditMode() {
  if (!drawerChannel.value) return
  drawerEditForm.name = drawerChannel.value.name || ''
  drawerEditForm.description = drawerChannel.value.description || ''
  drawerEditForm.configStr = formatJson(drawerChannel.value.config)
  updateMsg.value = ''
  drawerEditing.value = true
}

function cancelEditMode() {
  drawerEditing.value = false
  updateMsg.value = ''
}

async function doUpdateChannel() {
  if (!drawerChannel.value) return
  updatingChannel.value = true
  updateMsg.value = ''
  try {
    let config = {}
    if (drawerEditForm.configStr && drawerEditForm.configStr.trim()) {
      try {
        config = JSON.parse(drawerEditForm.configStr)
      } catch {
        updateOk.value = false
        updateMsg.value = '配置 JSON 格式不正确'
        updatingChannel.value = false
        return
      }
    }
    const result = await notificationService.updateChannel(drawerChannel.value.id, {
      name: drawerEditForm.name,
      description: drawerEditForm.description,
      config,
    })
    drawerChannel.value = { ...drawerChannel.value, ...result, name: drawerEditForm.name, description: drawerEditForm.description, config }
    drawerTitle.value = `渠道详情 — ${drawerChannel.value.name}`
    updateOk.value = true
    updateMsg.value = '保存成功'
    drawerEditing.value = false
    await loadChannels()
  } catch (e) {
    updateOk.value = false
    updateMsg.value = e?.message || '更新失败'
  } finally {
    updatingChannel.value = false
  }
}

function onDrawerClosed() {
  drawerChannel.value = null
  drawerEditing.value = false
  updateMsg.value = ''
  channelRecords.value = []
}

async function loadChannelRecords(channelId) {
  loadingChannelRecords.value = true
  try {
    const res = await notificationService.listRecords({ page: 1, page_size: 50, channel_id: channelId })
    channelRecords.value = res?.items || []
  } catch (e) {
    channelRecords.value = []
  } finally {
    loadingChannelRecords.value = false
  }
}

function openManualSend(c) {
  sendMsg.value = ''
  sendOk.value = false
  if (c) {
    sendForm.channel_id = c.id
    sendForm.recipient = ''
    sendForm.subject = '[手动测试] 大数据协同管理软件'
    sendForm.content = 'Hello from V1.0.'
  } else {
    sendForm.channel_id = channels.value.length > 0 ? channels.value[0].id : null
    sendForm.recipient = ''
    sendForm.subject = '[手动测试] 大数据协同管理软件'
    sendForm.content = 'Hello from V1.0.'
  }
  sendDialogVisible.value = true
}

function onSendDialogClosed() {
  sendMsg.value = ''
  sendOk.value = false
}

async function doSend() {
  if (!sendForm.channel_id) {
    sendOk.value = false
    sendMsg.value = '请选择通知渠道'
    return
  }
  sending.value = true
  sendMsg.value = ''
  try {
    const r = await notificationService.send({
      channel_id: sendForm.channel_id,
      recipient: sendForm.recipient || undefined,
      subject: sendForm.subject || undefined,
      content: sendForm.content || undefined,
    })
    sendOk.value = r?.status === 'sent'
    sendMsg.value = sendOk.value ? '发送成功' : (`发送失败：${r?.error || '未知错误'}`)
    await loadRecords()
    if (drawerChannel.value) {
      await loadChannelRecords(drawerChannel.value.id)
    }
  } catch (e) {
    sendOk.value = false
    sendMsg.value = e?.message || '发送失败'
  } finally {
    sending.value = false
  }
}

onMounted(() => { loadChannels(); loadRecords() })
</script>

<style scoped>
.page-container {
  padding: 24px;
  min-height: calc(100vh - 56px);
  background: #f5f7fa;
  display: block;
  gap: 0;
}

.page-header {
  margin-bottom: 20px;
}

.page-header h1 {
  font-size: 22px;
  font-weight: 600;
  margin: 0 0 4px;
  color: #1f2937;
}

.page-header p {
  font-size: 13px;
  color: #6b7280;
  margin: 0;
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
  padding: 16px;
}

.card-title {
  font-size: 13px;
  font-weight: 600;
  color: #1f2937;
}

.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-head-actions {
  display: flex;
  gap: 8px;
}

.w-full {
  width: 100%;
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

.data-table.clickable tbody tr {
  cursor: pointer;
}

.data-table-sm {
  font-size: 12px;
}

.data-table-sm th,
.data-table-sm td {
  padding: 6px 8px;
}

.channel-name {
  font-weight: 500;
  color: #1677ff;
  display: block;
}

.channel-desc {
  font-size: 11px;
  color: #9ca3af;
}

.drawer-body {
  padding-bottom: 0;
}

.drawer-actions {
  margin-top: 20px;
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}

.config-json {
  background: #f9fafb;
  padding: 10px 12px;
  border-radius: 6px;
  border: 1px solid #e5e7eb;
  font-size: 12px;
  max-height: 180px;
  overflow: auto;
  margin: 0;
  white-space: pre-wrap;
  word-break: break-all;
}

.drawer-history {
  margin-top: 24px;
  border-top: 1px solid #e5e7eb;
  padding-top: 16px;
}

.drawer-history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.drawer-history-header h4 {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
}
</style>
