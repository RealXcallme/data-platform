<template>
  <div class="page-container">
    <div class="page-header">
      <h1>告警通知集成配置</h1>
      <p>配置通知渠道并测试连通性，所有发送记录可在下方查看。</p>
    </div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <h2 class="section-title">新增通知渠道</h2>
      </template>
      <el-form :model="form" label-width="auto" label-position="top" class="form-grid">
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="例：核心任务告警-邮件" />
        </el-form-item>
        <el-form-item label="渠道类型">
          <el-select v-model="form.channel_type" style="width:100%">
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
        <el-button type="primary" :disabled="creating" @click="createChannel">
          {{ creating ? '保存中…' : '保存' }}
        </el-button>
      </div>
      <div v-if="createMsg" :class="['msg', createOk ? 'ok' : 'err']">{{ createMsg }}</div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <h2 class="section-title">已配置渠道</h2>
          <el-button size="small" @click="loadChannels">刷新</el-button>
        </div>
      </template>
      <el-table v-if="channels.length" :data="channels" v-loading="loadingChannels" empty-text="暂无渠道">
        <el-table-column label="ID" width="60">
          <template #default="{ row }">#{{ row.id }}</template>
        </el-table-column>
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="channel_type" label="类型" />
        <el-table-column label="状态">
          <template #default="{ row }">
            <span :class="'status-' + row.status">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="170" />
        <el-table-column label="操作" width="140">
          <template #default="{ row }">
            <el-button link type="primary" size="small" @click="openTest(row)">测试发送</el-button>
            <el-button link type="danger" size="small" @click="deleteChannel(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div v-else-if="!loadingChannels" class="empty">暂无渠道</div>
    </el-card>

    <el-card v-if="testTarget" shadow="never" class="section-card">
      <template #header>
        <h2 class="section-title">测试发送 — {{ testTarget.name }}</h2>
      </template>
      <el-form :model="testForm" label-width="auto" label-position="top" class="form-grid">
        <el-form-item label="收件人 (邮箱地址或为空)">
          <el-input v-model="testForm.recipient" />
        </el-form-item>
        <el-form-item label="主题">
          <el-input v-model="testForm.subject" />
        </el-form-item>
        <el-form-item label="内容" class="full-width">
          <el-input v-model="testForm.content" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <div class="actions">
        <el-button @click="testTarget = null">取消</el-button>
        <el-button type="primary" :disabled="testing" @click="doTest">
          {{ testing ? '发送中…' : '发送' }}
        </el-button>
      </div>
      <div v-if="testMsg" :class="['msg', testOk ? 'ok' : 'err']">{{ testMsg }}</div>
    </el-card>

    <el-card shadow="never" class="section-card">
      <template #header>
        <div class="card-head">
          <h2 class="section-title">最近发送记录</h2>
          <el-button size="small" @click="loadRecords">刷新</el-button>
        </div>
      </template>
      <el-table v-if="records.length" :data="records" v-loading="loadingRecords" empty-text="暂无记录">
        <el-table-column label="ID" width="60">
          <template #default="{ row }">#{{ row.id }}</template>
        </el-table-column>
        <el-table-column label="渠道">
          <template #default="{ row }">#{{ row.channel || '-' }}</template>
        </el-table-column>
        <el-table-column prop="channel_type" label="类型" />
        <el-table-column prop="recipient" label="收件人" />
        <el-table-column prop="subject" label="主题" />
        <el-table-column label="状态">
          <template #default="{ row }">
            <span :class="'status-' + row.status">{{ row.status }}</span>
          </template>
        </el-table-column>
        <el-table-column label="时间" width="170">
          <template #default="{ row }">{{ row.sent_at || row.created_at }}</template>
        </el-table-column>
      </el-table>
      <div v-else-if="!loadingRecords" class="empty">暂无记录</div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { notificationService } from '@/services/notification'
import { ElMessage, ElMessageBox } from 'element-plus'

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

const channelStatusLabels = { active: '运行中', inactive: '已停用' }
const recordStatusLabels = { sent: '发送成功', failed: '发送失败', pending: '待发送' }

const form = reactive({
  name: '', channel_type: 'dingtalk', webhook_url: '', from: '', description: '',
})
const testForm = reactive({ recipient: '', subject: '[测试] 大数据协同管理软件', content: 'Hello from V1.0.' })

async function loadChannels() {
  loadingChannels.value = true
  try {
    const res = await notificationService.listChannels({ page: 1, page_size: 50 })
    channels.value = (res.items || []).map(ch => ({
      id: ch.id,
      name: ch.name,
      channel_type: ch.channel_type,
      status: channelStatusLabels[ch.status] || ch.status,
      created_at: ch.created_at,
    }))
  } catch (e) {
    ElMessage.error('加载渠道失败')
  } finally {
    loadingChannels.value = false
  }
}

async function loadRecords() {
  loadingRecords.value = true
  try {
    const res = await notificationService.listRecords({ page: 1, page_size: 50 })
    records.value = (res.items || []).map(r => ({
      id: r.id,
      channel: r.channel,
      channel_type: r.channel_type,
      recipient: r.recipient,
      subject: r.subject,
      content: r.content,
      status: recordStatusLabels[r.status] || r.status,
      sent_at: r.sent_at,
      created_at: r.created_at,
      error: r.error,
    }))
  } catch (e) {
    ElMessage.error('加载记录失败')
  } finally {
    loadingRecords.value = false
  }
}

function createChannel() {
  if (!form.name.trim()) { createOk.value = false; createMsg.value = '请填写名称'; return }
  creating.value = true; createMsg.value = ''
  const payload = { name: form.name, channel_type: form.channel_type, config: {}, description: form.description, status: 'active' }
  if (form.channel_type !== 'email') {
    if (!form.webhook_url) { createOk.value = false; createMsg.value = '请填写 Webhook URL'; creating.value = false; return }
    payload.config.webhook_url = form.webhook_url
  } else {
    if (form.from) payload.config.from = form.from
  }
  notificationService.createChannel(payload).then(() => {
    createOk.value = true; createMsg.value = '已创建'
    form.name = ''; form.webhook_url = ''; form.from = ''; form.description = ''
    loadChannels()
  }).catch(e => {
    createOk.value = false
    createMsg.value = e?.response?.data?.detail || '创建失败'
  }).finally(() => {
    creating.value = false
  })
}

function deleteChannel(c) {
  ElMessageBox.confirm(
    `确认删除渠道「${c.name}」？`,
    '删除确认',
    { confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning' }
  ).then(async () => {
    try {
      await notificationService.deleteChannel(c.id)
      ElMessage.success('已删除')
      loadChannels()
    } catch (e) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

function openTest(c) {
  testTarget.value = c; testMsg.value = ''
}

function doTest() {
  if (!testTarget.value) return
  testing.value = true; testMsg.value = ''
  notificationService.testChannel(testTarget.value.id, {
    recipient: testForm.recipient || 'test@example.com',
    subject: testForm.subject,
    content: testForm.content,
  }).then(() => {
    testOk.value = true
    testMsg.value = '发送成功'
    loadRecords()
  }).catch(e => {
    testOk.value = false
    testMsg.value = e?.response?.data?.detail || '发送失败'
  }).finally(() => {
    testing.value = false
  })
}

onMounted(() => { loadChannels(); loadRecords() })
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; display: block; gap: 0; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }

.section-card { margin-bottom: 8px; border: 1px solid #e5e7eb; border-radius: 6px; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__header) { padding: 10px 16px; border-bottom: 1px solid #f3f4f6; }
.section-card :deep(.el-card__body) { padding: 16px; }

.card-title { font-size: 14px; font-weight: 600; color: #1f2937; }

.card-head { display: flex; justify-content: space-between; align-items: center; }

.form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0 16px; }
.form-grid :deep(.el-form-item) { margin-bottom: 12px; }
.form-grid :deep(.el-form-item__label) { font-size: 12px; color: #6b7280; }
.form-grid .full-width { grid-column: 1 / -1; }

.actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 16px; }

.msg { margin-top: 12px; font-size: 13px; padding: 8px 12px; border-radius: 6px; }
.msg.ok { background: #dcfce7; color: #166534; }
.msg.err { background: #fee2e2; color: #b91c1c; }

.empty { color: #9ca3af; font-size: 13px; padding: 16px 0; text-align: center; }
</style>
