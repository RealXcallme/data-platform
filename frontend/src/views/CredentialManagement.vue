<template>
  <div class="page-container">
    <h1 class="page-title">连接凭证安全管理</h1>
    <p class="page-subtitle">接入管理 > 凭证管理</p>

    <div class="warning-box">
      <p>凭证更新操作需要具备安全管理权限，且将影响相关数据源的连接。请谨慎操作。</p>
    </div>

    <div class="card">
      <div class="form-group">
        <label>目标数据源</label>
        <input v-model="form.targetDataSource" type="text" class="form-control" readonly />
      </div>

      <div class="form-group">
        <label>数据源类型</label>
        <input v-model="form.dataSourceType" type="text" class="form-control" readonly />
      </div>

      <div class="form-group">
        <label>凭证类型</label>
        <div class="radio-group">
          <label class="radio-item">
            <input v-model="form.credentialType" type="radio" value="password" />
            <span>密码</span>
          </label>
          <label class="radio-item">
            <input v-model="form.credentialType" type="radio" value="api" />
            <span>API密钥</span>
          </label>
          <label class="radio-item">
            <input v-model="form.credentialType" type="radio" value="certificate" />
            <span>证书</span>
          </label>
        </div>
      </div>

      <div class="form-group">
        <label>旧密码</label>
        <input v-model="form.oldPassword" type="password" class="form-control" />
      </div>

      <div class="form-group">
        <label>新密码</label>
        <input v-model="form.newPassword" type="password" class="form-control" placeholder="请输入新密码" />
      </div>

      <div class="form-group">
        <label>确认新密码</label>
        <input v-model="form.confirmPassword" type="password" class="form-control" placeholder="请再次输入新密码" />
      </div>

      <div class="form-group">
        <label>生效时间</label>
        <input v-model="form.effectiveTime" type="datetime-local" class="form-control" />
        <p class="form-hint">留空则立即生效</p>
      </div>

      <div class="form-group">
        <label>灰度生效</label>
        <div class="checkbox-item">
          <input v-model="form.grayRelease" type="checkbox" />
          <span>启用灰度发布，逐步生效</span>
        </div>
      </div>

      <div class="form-actions">
        <button class="btn btn-secondary">取消</button>
        <button class="btn btn-primary">保存并应用</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const form = reactive({
  targetDataSource: 'MySQL - 生产数据库',
  dataSourceType: 'MySQL',
  credentialType: 'password',
  oldPassword: '******',
  newPassword: '',
  confirmPassword: '',
  effectiveTime: '2024/01/15 11:00',
  grayRelease: false
})
</script>

<style scoped>
.page-container {
  padding: 24px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 8px;
}

.page-subtitle {
  font-size: 14px;
  color: #6b7280;
  margin-bottom: 24px;
}

.warning-box {
  background: #fffbeb;
  border: 1px solid #fef3c7;
  border-radius: 6px;
  padding: 16px;
  margin-bottom: 24px;
}

.warning-box p {
  color: #92400e;
  font-size: 14px;
  margin: 0;
}

.card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  padding: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  margin-bottom: 8px;
}

.form-control {
  width: 100%;
  max-width: 400px;
  padding: 10px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.3s;
}

.form-control:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.form-control:readonly {
  background: #f9fafb;
  color: #6b7280;
}

.form-hint {
  font-size: 12px;
  color: #9ca3af;
  margin: 4px 0 0 0;
}

.radio-group {
  display: flex;
  gap: 24px;
}

.radio-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.radio-item input[type="radio"] {
  width: 18px;
  height: 18px;
}

.radio-item span {
  font-size: 14px;
  color: #374151;
}

.checkbox-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.checkbox-item input[type="checkbox"] {
  width: 18px;
  height: 18px;
}

.checkbox-item span {
  font-size: 14px;
  color: #374151;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 32px;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-primary {
  background: #2563eb;
  color: white;
}

.btn-primary:hover {
  background: #1d4ed8;
}

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
}

.btn-secondary:hover {
  background: #e5e7eb;
}
</style>