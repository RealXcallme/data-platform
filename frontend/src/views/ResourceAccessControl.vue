<template>
  <div class="page-container">
    <div class="page-header">
      <h1>资源级访问控制</h1>
      <p>精细化管理资源级别的访问权限</p>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>资源授权列表</h2>
        <button class="btn btn-primary" @click="showModal = true">添加授权</button>
      </div>
      <table class="auth-table">
        <thead>
          <tr>
            <th>用户/角色</th>
            <th>类型</th>
            <th>有效时间</th>
            <th>权限</th>
            <th>条件</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(auth, index) in authList" :key="index">
            <td>{{ auth.user }}</td>
            <td>{{ auth.type }}</td>
            <td>{{ auth.timeRange }}</td>
            <td>{{ auth.permission }}</td>
            <td>{{ auth.condition }}</td>
            <td><span :class="['status-badge', auth.status]">{{ auth.statusText }}</span></td>
            <td><a href="#" class="action-link">查看历史</a></td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>添加新授权</h3>
          <button class="close-btn" @click="showModal = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>被授权者</label>
            <input type="text" v-model="newAuth.user" class="form-input" placeholder="输入用户名或角色名" />
          </div>
          <div class="form-group">
            <label>类型</label>
            <select v-model="newAuth.type" class="form-select">
              <option value="user">用户</option>
              <option value="role">角色</option>
            </select>
          </div>
          <div class="form-group">
            <label>操作范围</label>
            <div class="checkbox-group">
              <label class="checkbox-item">
                <input type="checkbox" v-model="newAuth.permissions.read" />
                <span>读</span>
              </label>
              <label class="checkbox-item">
                <input type="checkbox" v-model="newAuth.permissions.write" />
                <span>写</span>
              </label>
              <label class="checkbox-item">
                <input type="checkbox" v-model="newAuth.permissions.delete" />
                <span>删除</span>
              </label>
            </div>
          </div>
          <div class="form-group">
            <label>条件/标签</label>
            <input type="text" v-model="newAuth.condition" class="form-input" placeholder="例如: 按标签过滤'高优先级'或按字段过滤'region=east'" />
          </div>
          <div class="form-group">
            <label>有效开始时间</label>
            <div class="time-input-group">
              <input type="text" v-model="newAuth.startTime" class="time-input" placeholder="yyyy/mm/dd --:--" />
              <input type="text" v-model="newAuth.startTimeEnd" class="time-input" placeholder="yyyy/mm/dd --:--" />
            </div>
          </div>
          <div class="form-group">
            <label>有效结束时间 (留空表示永久)</label>
            <div class="time-input-group">
              <input type="text" v-model="newAuth.endTime" class="time-input" placeholder="yyyy/mm/dd --:--" />
              <input type="text" v-model="newAuth.endTimeEnd" class="time-input" placeholder="yyyy/mm/dd --:--" />
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-outline" @click="showModal = false">取消</button>
          <button class="btn btn-primary" @click="saveAuth">保存</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

const showModal = ref(false)

const newAuth = reactive({
  user: '',
  type: 'user',
  permissions: {
    read: false,
    write: false,
    delete: false
  },
  condition: '',
  startTime: '',
  startTimeEnd: '',
  endTime: '',
  endTimeEnd: ''
})

const authList = [
  { user: '数据开发部', type: '角色', timeRange: '2024-01-10 - 永久', permission: '读', condition: '-', status: 'active', statusText: '生效中' },
  { user: '角色组', type: '角色', timeRange: '2024-01-01 - 永久', permission: '读', condition: '-', status: 'active', statusText: '生效中' },
  { user: '分析师B', type: '用户', timeRange: '2024-01-01 - 2024-12-31', permission: '读, 写', condition: '字段过滤', status: 'pending', statusText: '待审批' }
]

const saveAuth = () => {
  showModal.value = false
}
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

.auth-table {
  width: 100%;
  border-collapse: collapse;
}

.auth-table th,
.auth-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  font-size: 14px;
}

.auth-table th {
  font-weight: 600;
  color: #6b7280;
  background: #f9fafb;
}

.auth-table td {
  color: #374151;
}

.status-badge {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 12px;
  font-weight: 500;
}

.status-badge.active {
  background: #d1fae5;
  color: #065f46;
}

.status-badge.pending {
  background: #fef3c7;
  color: #d97706;
}

.action-link {
  color: #2563eb;
  text-decoration: none;
  font-size: 13px;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 8px;
  width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #e5e7eb;
}

.modal-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.close-btn {
  font-size: 24px;
  background: none;
  border: none;
  cursor: pointer;
  color: #6b7280;
}

.modal-body {
  padding: 20px;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #374151;
  margin-bottom: 8px;
}

.form-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  box-sizing: border-box;
}

.form-select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  background: white;
}

.checkbox-group {
  display: flex;
  gap: 20px;
}

.checkbox-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #374151;
}

.time-input-group {
  display: flex;
  gap: 12px;
}

.time-input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 13px;
}

.modal-footer {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  padding: 16px 20px;
  border-top: 1px solid #e5e7eb;
}
</style>