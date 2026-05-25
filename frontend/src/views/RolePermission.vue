<template>
  <div class="page-container">
    <div class="page-header">
      <h1>角色与权限矩阵</h1>
      <p>权限中心 - 精细化管理用户角色及其访问权限</p>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>角色配置</h2>
        <div class="card-actions">
          <button class="btn btn-outline">取消</button>
          <button class="btn btn-primary">保存配置</button>
        </div>
      </div>

      <div class="config-layout">
        <div class="role-info">
          <h3>角色信息</h3>
          <div class="form-group">
            <label>角色名称</label>
            <input type="text" v-model="role.name" class="form-input" placeholder="例如：数据分析师" />
          </div>
          <div class="form-group">
            <label>角色描述</label>
            <textarea v-model="role.description" class="form-textarea" placeholder="简要描述该角色的职责和权限范围"></textarea>
          </div>
        </div>

        <div class="permission-matrix">
          <h3>权限矩阵</h3>
          <div class="matrix-header">
            <div class="matrix-col menu-col">菜单/功能</div>
            <div class="matrix-col">查看</div>
            <div class="matrix-col">编辑</div>
            <div class="matrix-col">删除</div>
            <div class="matrix-col">导出</div>
            <div class="matrix-col">操作级别</div>
          </div>
          <div class="matrix-body">
            <div v-for="(item, index) in permissions" :key="index" class="matrix-row">
              <div class="matrix-col menu-col">{{ item.name }}</div>
              <div class="matrix-col">
                <input type="checkbox" v-model="item.view" />
              </div>
              <div class="matrix-col">
                <input type="checkbox" v-model="item.edit" />
              </div>
              <div class="matrix-col">
                <input type="checkbox" v-model="item.delete" />
              </div>
              <div class="matrix-col">
                <input type="checkbox" v-model="item.export" />
              </div>
              <div class="matrix-col">
                <select v-model="item.level" class="level-select">
                  <option value="unlimited">无限制</option>
                  <option value="limited">受限</option>
                  <option value="readonly">只读</option>
                </select>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const role = reactive({
  name: '',
  description: ''
})

const permissions = reactive([
  { name: '数据源接入', view: true, edit: true, delete: false, export: true, level: 'unlimited' },
  { name: 'ETL清洗', view: true, edit: true, delete: false, export: true, level: 'unlimited' },
  { name: '任务调度', view: true, edit: false, delete: false, export: true, level: 'unlimited' },
  { name: '可视化分析', view: true, edit: true, delete: false, export: true, level: 'unlimited' },
  { name: '权限管理', view: true, edit: false, delete: false, export: false, level: 'readonly' }
])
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

.card-actions {
  display: flex;
  gap: 12px;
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

.config-layout {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 24px;
}

.role-info {
  background: #f9fafb;
  border-radius: 8px;
  padding: 20px;
}

.role-info h3 {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 16px 0;
}

.form-group {
  margin-bottom: 16px;
}

.form-group label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #4b5563;
  margin-bottom: 8px;
}

.form-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
}

.form-textarea {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  min-height: 100px;
  resize: vertical;
}

.permission-matrix {
  background: #f9fafb;
  border-radius: 8px;
  padding: 20px;
}

.permission-matrix h3 {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 16px 0;
}

.matrix-header {
  display: grid;
  grid-template-columns: 180px repeat(5, 1fr);
  background: #e5e7eb;
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 4px;
}

.matrix-col {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 500;
  color: #374151;
}

.matrix-col.menu-col {
  justify-content: flex-start;
}

.matrix-row {
  display: grid;
  grid-template-columns: 180px repeat(5, 1fr);
  background: white;
  padding: 12px;
  border-bottom: 1px solid #e5e7eb;
}

.matrix-row:last-child {
  border-bottom: none;
}

.level-select {
  padding: 4px 8px;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  font-size: 12px;
  background: white;
}
</style>