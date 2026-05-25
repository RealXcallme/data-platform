<template>
  <div class="page-container">
    <div class="page-header">
      <h1>数据集共享与权限</h1>
      <p>管理数据集的访问权限，实现团队成员间的安全协作</p>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>数据集列表</h2>
        <button class="btn btn-primary">数据集共享</button>
      </div>
      <table class="dataset-table">
        <thead>
          <tr>
            <th>数据集名称</th>
            <th>创建者</th>
            <th>创建时间</th>
            <th>最后修改</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(dataset, index) in datasets" :key="index">
            <td>{{ dataset.name }}</td>
            <td>{{ dataset.creator }}</td>
            <td>{{ dataset.createdAt }}</td>
            <td>{{ dataset.updatedAt }}</td>
            <td><span :class="['status-badge', dataset.status]">{{ dataset.statusText }}</span></td>
            <td class="actions">
              <a href="#" class="action-link">查看</a>
              <a href="#" class="action-link">共享</a>
              <a href="#" class="action-link">删除</a>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="section-card">
      <h2>共享记录</h2>
      <table class="share-table">
        <thead>
          <tr>
            <th>数据集名称</th>
            <th>共享对象</th>
            <th>权限级别</th>
            <th>共享时间</th>
            <th>有效期至</th>
            <th>备注</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(share, index) in shareRecords" :key="index">
            <td>{{ share.dataset }}</td>
            <td>{{ share.target }}</td>
            <td>{{ share.permission }}</td>
            <td>{{ share.sharedAt }}</td>
            <td>{{ share.expiresAt }}</td>
            <td>{{ share.note }}</td>
            <td><span class="status-badge active">{{ share.status }}</span></td>
            <td class="actions">
              <a href="#" class="action-link">撤销</a>
              <a href="#" class="action-link">编辑</a>
            </td>
          </tr>
        </tbody>
      </table>
      <div class="export-btn">
        <button class="btn btn-outline">导出全部记录</button>
      </div>
    </div>
  </div>
</template>

<script setup>
const datasets = [
  { name: '用户行为日志', creator: '张三', createdAt: '2024-01-10 09:00:00', updatedAt: '2024-01-15 11:00:00', status: 'normal', statusText: '正常' },
  { name: '销售订单数据', creator: '李四', createdAt: '2024-01-12 14:30:00', updatedAt: '2024-01-14 16:00:00', status: 'normal', statusText: '正常' },
  { name: '销售订单数据', creator: '李四', createdAt: '2024-01-12 14:30:00', updatedAt: '2024-01-14 16:00:00', status: 'normal', statusText: '正常' },
  { name: '生产线设备状态', creator: '王五', createdAt: '2024-01-14 10:00:00', updatedAt: '2024-01-14 10:00:00', status: 'pending', statusText: '待处理' },
  { name: '生产线活动数据', creator: '张三', createdAt: '2024-01-11 11:15:00', updatedAt: '2024-01-13 10:30:00', status: 'warning', statusText: '异常' },
  { name: '市场活动数据', creator: '张三', createdAt: '2024-01-11 11:15:00', updatedAt: '2024-01-13 10:30:00', status: 'warning', statusText: '异常' }
]

const shareRecords = [
  { dataset: '用户行为日志', target: '开发团队', permission: '查看', sharedAt: '2024-01-15 10:00:00', expiresAt: '2024-02-15', note: '用于分析用户增长', status: '有效' },
  { dataset: '销售订单数据', target: '赵六', permission: '编辑', sharedAt: '2024-01-14 15:00:00', expiresAt: '无', note: '协助李四处理订单异常', status: '有效' },
  { dataset: '生产线设备状态', target: '生产部(部门)', permission: '查看', sharedAt: '2024-01-15 08:30:00', expiresAt: '无', note: '实时监控', status: '有效' }
]
</script>

<style scoped>
.page-container {
  padding: 24px;
  min-height: calc(100vh - 60px);
  background: #f5f7fa;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px 0;
}

.page-header p {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}

.section-card {
  background: white;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-header h2 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.btn {
  padding: 10px 20px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  border: none;
  transition: all 0.3s;
}

.btn-primary {
  background: #2563eb;
  color: white;
}

.btn-primary:hover {
  background: #1d4ed8;
}

.btn-outline {
  background: white;
  color: #374151;
  border: 1px solid #e5e7eb;
}

.btn-outline:hover {
  background: #f3f4f6;
}

.dataset-table,
.share-table {
  width: 100%;
  border-collapse: collapse;
}

.dataset-table th,
.dataset-table td,
.share-table th,
.share-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  font-size: 14px;
}

.dataset-table th,
.share-table th {
  font-weight: 600;
  color: #6b7280;
  background: #f9fafb;
}

.dataset-table td,
.share-table td {
  color: #374151;
}

.status-badge {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 12px;
  font-weight: 500;
}

.status-badge.normal {
  background: #d1fae5;
  color: #065f46;
}

.status-badge.pending {
  background: #dbeafe;
  color: #1e40af;
}

.status-badge.warning {
  background: #fef3c7;
  color: #d97706;
}

.status-badge.active {
  background: #d1fae5;
  color: #065f46;
}

.actions {
  display: flex;
  gap: 16px;
}

.action-link {
  color: #2563eb;
  text-decoration: none;
  font-size: 13px;
}

.section-card h2 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 20px 0;
}

.export-btn {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
</style>