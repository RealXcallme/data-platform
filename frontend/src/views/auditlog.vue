<template>
  <div class="page-container">
    <div class="page-header">
      <h1>审计日志</h1>
      <p>查看系统操作记录，按模块、操作、状态等维度进行筛选。</p>
    </div>

    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">审计日志</span>
      </template>

      <el-form :model="filter" inline class="search-form">
        <el-form-item label="模块">
          <el-select v-model="filter.module" placeholder="全部" clearable size="small">
            <el-option label="数据源" value="datasource" />
            <el-option label="同步" value="sync" />
            <el-option label="ETL" value="etl" />
            <el-option label="安全" value="security" />
            <el-option label="认证" value="auth" />
            <el-option label="调度" value="schedule" />
            <el-option label="通知" value="notification" />
          </el-select>
        </el-form-item>
        <el-form-item label="操作">
          <el-select v-model="filter.action" placeholder="全部" clearable size="small">
            <el-option label="创建" value="create" />
            <el-option label="更新" value="update" />
            <el-option label="删除" value="delete" />
            <el-option label="登录" value="login" />
            <el-option label="登出" value="logout" />
            <el-option label="启用" value="enable" />
            <el-option label="禁用" value="disable" />
            <el-option label="执行" value="execute" />
          </el-select>
        </el-form-item>
        <el-form-item label="操作人">
          <el-input v-model="filter.operator" placeholder="请输入" clearable size="small" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filter.status" placeholder="全部" clearable size="small">
            <el-option label="成功" value="success" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker v-model="filter.start_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" size="small" />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker v-model="filter.end_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" size="small" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="small" @click="handleSearch">搜索</el-button>
          <el-button size="small" @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <el-alert v-if="error" :title="error" type="error" show-icon closable @close="error = ''" class="error-banner" />

      <el-table
        v-loading="loading"
        :data="list"
        stripe
        size="small"
        style="width: 100%"
        empty-text="暂无审计记录"
      >
        <el-table-column prop="created_at" label="创建时间" width="160" />
        <el-table-column prop="module" label="操作模块" width="100" />
        <el-table-column prop="action" label="操作动作" width="100" />
        <el-table-column prop="resource_type" label="资源类型" width="120" />
        <el-table-column prop="resource_name" label="资源名称" min-width="140" show-overflow-tooltip />
        <el-table-column prop="operator" label="操作人" width="100" />
        <el-table-column prop="role" label="角色" width="90" />
        <el-table-column prop="method" label="请求方法" width="90" />
        <el-table-column prop="ip" label="IP" width="130" />
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
      </el-table>

      <div v-if="!loading && list.length === 0 && !error" class="empty-text">暂无审计记录</div>

      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          size="small"
          @current-change="loadData"
          @size-change="page = 1; loadData()"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { auditService } from '@/services/audit'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const error = ref('')
const page = ref(1)
const pageSize = ref(50)

const filter = reactive({
  module: '',
  action: '',
  operator: '',
  status: '',
  start_date: '',
  end_date: '',
})

function loadData() {
  loading.value = true
  error.value = ''
  const params = {
    page: page.value,
    page_size: pageSize.value,
  }
  Object.keys(filter).forEach((key) => {
    if (filter[key] !== '' && filter[key] != null) {
      params[key] = filter[key]
    }
  })
  auditService.list(params)
    .then((res) => {
      list.value = res.items || []
      total.value = res.total || 0
    })
    .catch((e) => {
      error.value = e?.message || '加载失败'
      list.value = []
    })
    .finally(() => {
      loading.value = false
    })
}

function handleSearch() {
  page.value = 1
  loadData()
}

function handleReset() {
  filter.module = ''
  filter.action = ''
  filter.operator = ''
  filter.status = ''
  filter.start_date = ''
  filter.end_date = ''
  page.value = 1
  loadData()
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; display: block; gap: 0; }
.page-header { margin-bottom: 12px; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }
.section-card { margin-bottom: 8px; border: 1px solid #e5e7eb; border-radius: 6px; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__header) { padding: 10px 16px; border-bottom: 1px solid #f3f4f6; }
.section-card :deep(.el-card__body) { padding: 16px; }
.card-title { font-size: 14px; font-weight: 600; color: #1f2937; }

.search-form { margin-bottom: 12px; }
.search-form :deep(.el-form-item) { margin-bottom: 8px; margin-right: 16px; }
.search-form :deep(.el-form-item__label) { font-size: 12px; color: #6b7280; }

.error-banner { margin-bottom: 12px; }

.empty-text { text-align: center; padding: 40px 0; color: #86909c; font-size: 13px; }

.pagination-wrap { display: flex; justify-content: flex-end; padding-top: 12px; }
</style>
