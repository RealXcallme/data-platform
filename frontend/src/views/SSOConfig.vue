<template>
  <div class="page-container">
    <div class="page-header">
      <h1>用户权限</h1>
      <p>精细化权限管理与协同，确保数据安全与合规。</p>
    </div>

    <div class="section-card">
      <h2>身份与单点登录 (SSO) 配置</h2>
      <div class="sso-grid">
        <div class="form-group">
          <label>身份提供者类型</label>
          <select v-model="ssoConfig.provider" class="form-select">
            <option value="saml">SAML 2.0</option>
            <option value="oauth">OAuth 2.0</option>
            <option value="ldap">LDAP</option>
          </select>
        </div>
        <div class="form-group">
          <label>元数据/证书上传</label>
          <div class="file-upload">
            <input type="file" id="metadata-file" class="file-input" />
            <label for="metadata-file" class="file-label">Choose File</label>
            <span class="file-info">No file chosen</span>
            <span class="file-hint">支持 .xml (SAML Metadata) 或 .crt/.cer (X.509 Certificate) 文件</span>
          </div>
        </div>
        <div class="form-group">
          <label>端点URL (Endpoint URL)</label>
          <input type="text" v-model="ssoConfig.endpoint" class="form-input" placeholder="例如: https://sso.example.com/idp/metadata.xml" />
          <span class="hint">例如: https://sso.example.com/idp/metadata.xml</span>
        </div>
        <div class="form-group">
          <label>实体ID (Entity ID)</label>
          <input type="text" v-model="ssoConfig.entityId" class="form-input" placeholder="例如: https://app.yourcompany.com/sso/metadata" />
        </div>
        <div class="form-group">
          <label>用户字段映射</label>
          <select v-model="ssoConfig.userField" class="form-select">
            <option value="nameid">NameID (SAML)</option>
            <option value="email">Email</option>
            <option value="username">Username</option>
          </select>
        </div>
        <div class="form-group">
          <label>角色同步规则</label>
          <input type="text" v-model="ssoConfig.roleMapping" class="form-input" placeholder="例如: SAML Attributes 'groups' to Role mapping" />
          <span class="hint">例如: SAML Attributes 'groups' to Role mapping</span>
        </div>
        <div class="form-group">
          <label>密钥/Secret (OAuth/LDAP)</label>
          <input type="password" v-model="ssoConfig.secret" class="form-input" placeholder="此字段对管理员可见，用于安全存储" />
          <span class="hint">此字段对管理员可见，用于安全存储</span>
        </div>
        <div class="form-group">
          <label>密钥/Secret 确认</label>
          <input type="password" v-model="ssoConfig.secretConfirm" class="form-input" placeholder="请再次输入以确认" />
          <span class="hint">请再次输入以确认</span>
        </div>
      </div>
      <div class="form-actions">
        <button class="btn btn-outline">连通性测试</button>
        <button class="btn btn-primary">保存配置</button>
        <span class="status-indicator">• 未连接</span>
      </div>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>登录与断言审计日志</h2>
        <div class="card-actions">
          <button class="btn btn-outline">刷新</button>
          <button class="btn btn-primary">导出报表</button>
        </div>
      </div>
      <table class="audit-table">
        <thead>
          <tr>
            <th>时间戳</th>
            <th>用户名</th>
            <th>身份提供者</th>
            <th>登录状态</th>
            <th>断言失败原因</th>
            <th>IP地址</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(log, index) in auditLogs" :key="index">
            <td>{{ log.timestamp }}</td>
            <td>{{ log.username }}</td>
            <td>{{ log.provider }}</td>
            <td><span :class="['status-badge', log.status]">{{ log.statusText }}</span></td>
            <td>{{ log.reason }}</td>
            <td>{{ log.ip }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const ssoConfig = reactive({
  provider: 'saml',
  endpoint: '',
  entityId: '',
  userField: 'nameid',
  roleMapping: '',
  secret: '',
  secretConfirm: ''
})

const auditLogs = [
  { timestamp: '2024-01-15 11:05:30', username: 'admin', provider: 'SAML 2.0', status: 'success', statusText: '成功', reason: '-', ip: '192.168.1.100' },
  { timestamp: '2024-01-15 10:30:15', username: 'user1', provider: 'SAML 2.0', status: 'success', statusText: '成功', reason: '-', ip: '192.168.1.101' },
  { timestamp: '2024-01-15 09:15:45', username: 'user2', provider: 'SAML 2.0', status: 'failed', statusText: '失败', reason: 'Invalid Signature', ip: '192.168.1.102' }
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

.section-card h2 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 20px 0;
}

.sso-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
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

.hint {
  display: block;
  font-size: 12px;
  color: #9ca3af;
  margin-top: 4px;
}

.file-upload {
  display: flex;
  align-items: center;
  gap: 12px;
}

.file-input {
  display: none;
}

.file-label {
  padding: 8px 16px;
  background: #2563eb;
  color: white;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
}

.file-info {
  font-size: 13px;
  color: #6b7280;
}

.file-hint {
  display: block;
  font-size: 12px;
  color: #9ca3af;
  margin-top: 4px;
}

.form-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid #f3f4f6;
}

.btn {
  padding: 10px 24px;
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

.status-indicator {
  color: #ef4444;
  font-size: 14px;
  font-weight: 500;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-actions {
  display: flex;
  gap: 12px;
}

.audit-table {
  width: 100%;
  border-collapse: collapse;
}

.audit-table th,
.audit-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #f3f4f6;
  font-size: 14px;
}

.audit-table th {
  font-weight: 600;
  color: #6b7280;
  background: #f9fafb;
}

.audit-table td {
  color: #374151;
}

.status-badge {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 12px;
  font-weight: 500;
}

.status-badge.success {
  background: #d1fae5;
  color: #065f46;
}

.status-badge.failed {
  background: #fee2e2;
  color: #b91c1c;
}
</style>