<template>
  <div class="page-container">
    <div class="page-header">
      <h1>我的公告</h1>
      <p>查看与我相关的公告，标记已读并确认回执</p>
    </div>

    <el-card shadow="never" class="section-card">
      <div class="toolbar">
        <el-input v-model="searchKeyword" placeholder="搜索标题或内容" clearable style="width: 240px" @clear="fetchList" @keyup.enter="fetchList">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="filterPriority" placeholder="优先级" clearable style="width: 120px" @change="fetchList">
          <el-option label="紧急" value="critical" />
          <el-option label="高" value="high" />
          <el-option label="普通" value="standard" />
          <el-option label="低" value="low" />
        </el-select>
        <el-button @click="fetchList">搜索</el-button>
      </div>

      <div v-loading="loading">
        <el-empty v-if="!loading && !announcements.length" description="暂无公告" :image-size="100" />
        <div v-else class="announcement-list">
          <div v-for="item in announcements" :key="item.id" class="ann-card" :class="{ 'is-critical': item.priority === 'critical' }">
            <div class="ann-header">
              <div class="ann-title-row">
                <el-tag :type="priorityTag(item.priority)" size="small" class="ann-priority">{{ priorityLabel(item.priority) }}</el-tag>
                <span class="ann-title">{{ item.title }}</span>
                <el-tag v-if="item.is_read" size="small" type="success" effect="plain">已读</el-tag>
                <el-tag v-if="item.has_receipt" size="small" type="warning" effect="plain">已回执</el-tag>
              </div>
              <div class="ann-meta">
                <span>{{ item.created_by?.username || '-' }}</span>
                <span class="dot">·</span>
                <span>{{ formatTime(item.created_at) }}</span>
                <span v-if="item.expires_at" class="dot">·</span>
                <span v-if="item.expires_at">过期：{{ formatTime(item.expires_at) }}</span>
              </div>
            </div>
            <div class="ann-body">
              <div class="ann-content">{{ item.content?.substring(0, 200) }}{{ item.content?.length > 200 ? '...' : '' }}</div>
            </div>
            <div class="ann-actions">
              <el-button link type="primary" size="small" @click="openDetail(item)">查看详情</el-button>
              <el-button v-if="!item.is_read" link type="success" size="small" @click="handleMarkRead(item)">标记已读</el-button>
              <el-button v-if="!item.has_receipt" link type="warning" size="small" @click="openReceipt(item)">确认回执</el-button>
            </div>
          </div>
        </div>
      </div>

      <div class="pagination-wrap" v-if="total > pageSize">
        <el-pagination
          v-model:current-page="page" :page-size="pageSize" :total="total"
          layout="total, prev, pager, next" @current-change="fetchList"
        />
      </div>
    </el-card>

    <el-dialog v-model="detailVisible" title="公告详情" width="600px">
      <div class="detail-body">
        <div class="detail-meta">
          <el-tag :type="priorityTag(detailItem.priority)" size="small">{{ priorityLabel(detailItem.priority) }}</el-tag>
          <span>发布人：{{ detailItem.created_by?.username || '-' }}</span>
          <span>时间：{{ formatTime(detailItem.created_at) }}</span>
        </div>
        <div class="detail-content">{{ detailItem.content }}</div>
      </div>
      <template #footer>
        <el-button v-if="!detailItem.is_read" type="success" @click="handleMarkRead(detailItem)">标记已读</el-button>
        <el-button v-if="!detailItem.has_receipt" type="warning" @click="openReceipt(detailItem); detailVisible = false">确认回执</el-button>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="receiptVisible" title="确认回执" width="400px">
      <el-input v-model="receiptNotes" type="textarea" :rows="3" placeholder="请输入回执备注（可选）" />
      <template #footer>
        <el-button @click="receiptVisible = false">取消</el-button>
        <el-button type="primary" :loading="receiptSubmitting" @click="handleReceiptConfirm">确认回执</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { announcementService } from '@/services'

const loading = ref(false)
const announcements = ref([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchKeyword = ref('')
const filterPriority = ref('')

const detailVisible = ref(false)
const detailItem = reactive({})

const receiptVisible = ref(false)
const receiptNotes = ref('')
const receiptSubmitting = ref(false)
const receiptItem = ref(null)

function priorityTag(p) {
  const map = { critical: 'danger', high: 'warning', standard: 'info', low: '' }
  return map[p] || 'info'
}

function priorityLabel(p) {
  const map = { critical: '紧急', high: '高', standard: '普通', low: '低' }
  return map[p] || p
}

function formatTime(v) {
  if (!v) return '-'
  return new Date(v).toLocaleString('zh-CN')
}

async function fetchList() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (searchKeyword.value) params.keyword = searchKeyword.value
    if (filterPriority.value) params.priority = filterPriority.value
    const res = await announcementService.myList(params)
    announcements.value = res.items || []
    total.value = res.total || 0
  } catch (e) {
    announcements.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function openDetail(item) {
  Object.assign(detailItem, item)
  detailVisible.value = true
}

async function handleMarkRead(item) {
  try {
    await announcementService.markRead(item.id)
    ElMessage.success('已标记为已读')
    item.is_read = true
  } catch (e) {
    ElMessage.error(e?.message || '操作失败')
  }
}

function openReceipt(item) {
  receiptItem.value = item
  receiptNotes.value = ''
  receiptVisible.value = true
}

async function handleReceiptConfirm() {
  receiptSubmitting.value = true
  try {
    const data = receiptNotes.value ? { notes: receiptNotes.value } : {}
    await announcementService.confirmReceipt(receiptItem.value.id, data)
    ElMessage.success('回执已确认')
    receiptItem.value.has_receipt = true
    receiptVisible.value = false
  } catch (e) {
    ElMessage.error(e?.message || '回执失败')
  } finally {
    receiptSubmitting.value = false
  }
}

onMounted(() => {
  fetchList()
})
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; }
.page-header { margin-bottom: 12px; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }
.section-card { border: 1px solid #e5e7eb; border-radius: 6px; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__body) { padding: 16px; }
.toolbar { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; }
.announcement-list { display: flex; flex-direction: column; gap: 12px; }
.ann-card { border: 1px solid #e5e7eb; border-radius: 6px; padding: 16px; background: #fff; transition: box-shadow .2s; }
.ann-card:hover { box-shadow: 0 2px 8px rgba(0,0,0,.06); }
.ann-card.is-critical { border-left: 3px solid #f56c6c; }
.ann-header { margin-bottom: 8px; }
.ann-title-row { display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }
.ann-title { font-size: 15px; font-weight: 600; color: #1f2937; }
.ann-priority { flex-shrink: 0; }
.ann-meta { font-size: 12px; color: #9ca3af; display: flex; align-items: center; gap: 4px; }
.ann-meta .dot { margin: 0 2px; }
.ann-body { margin-bottom: 8px; }
.ann-content { font-size: 13px; color: #4b5563; line-height: 1.6; white-space: pre-wrap; }
.ann-actions { display: flex; gap: 8px; }
.pagination-wrap { display: flex; justify-content: flex-end; margin-top: 12px; }
.detail-body { display: flex; flex-direction: column; gap: 12px; }
.detail-meta { display: flex; align-items: center; gap: 12px; font-size: 12px; color: #9ca3af; }
.detail-content { font-size: 14px; color: #374151; line-height: 1.8; white-space: pre-wrap; }
</style>
