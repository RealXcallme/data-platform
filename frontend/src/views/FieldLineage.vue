<template>
  <div class="page-container">
    <div class="page-header">
      <h1>清洗设计</h1>
      <p>可视化ETL数据清洗 - 字段血缘与影响分析</p>
    </div>

    <div class="content-wrapper">
      <div class="main-content">
        <div class="section-card">
          <h2>字段血缘与影响分析</h2>
          <div class="lineage-canvas">
            <div class="lineage-node source">
              <div class="node-title">user_id</div>
              <div class="node-table">users_source</div>
            </div>
            <div class="lineage-node source">
              <div class="node-title">user_name</div>
              <div class="node-table">users_source</div>
            </div>
            <div class="lineage-node target">
              <div class="node-title">user_id_cleaned</div>
              <div class="node-table">users_cleaned</div>
            </div>
            <svg class="connection-lines">
              <line x1="180" y1="80" x2="420" y2="80" stroke="#9ca3af" stroke-width="2" stroke-dasharray="5,5"/>
            </svg>
          </div>
        </div>

        <div class="section-card">
          <h2>近期审计日志 (血缘查询相关)</h2>
          <table class="audit-table">
            <thead>
              <tr>
                <th>时间</th>
                <th>用户</th>
                <th>操作</th>
                <th>目标</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>2024-01-15 11:05:30</td>
                <td>管理员</td>
                <td>血缘查询</td>
                <td>字段:user_id</td>
              </tr>
              <tr>
                <td>2024-01-15 11:05:30</td>
                <td>管理员</td>
                <td>血缘查询</td>
                <td>字段:user_name</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="side-panel">
        <div class="section-card">
          <h3>字段详情</h3>
          <div class="detail-item">
            <span class="label">字段名称</span>
            <span class="value">user_id</span>
          </div>
          <div class="detail-item">
            <span class="label">所属表</span>
            <span class="value">users_source</span>
          </div>
          <div class="detail-item">
            <span class="label">来源节点</span>
            <span class="value">无</span>
          </div>
          <div class="detail-item">
            <span class="label">来源字段</span>
            <span class="value">无</span>
          </div>
          <div class="detail-item">
            <span class="label">清洗规则</span>
            <span class="value">无</span>
          </div>
          <div class="detail-item">
            <span class="label">下游消费者</span>
            <span class="value highlight">user_id_cleaned (users_cleaned)</span>
          </div>
          <div class="detail-item">
            <span class="label">状态</span>
            <span class="value status normal">正常</span>
          </div>
          <div class="detail-item full">
            <span class="label">影响范围说明</span>
            <span class="value">该字段的变更将影响下游reporting_data表中的user_id, order_total, product_info字段。</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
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

.content-wrapper {
  display: flex;
  gap: 24px;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.side-panel {
  width: 320px;
}

.section-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.section-card h2 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 16px 0;
}

.section-card h3 {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 16px 0;
}

.lineage-canvas {
  position: relative;
  height: 300px;
  background: #f9fafb;
  border-radius: 8px;
  padding: 40px;
  display: flex;
  align-items: center;
  justify-content: space-around;
}

.connection-lines {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.lineage-node {
  background: white;
  border-radius: 8px;
  padding: 12px 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  text-align: center;
  min-width: 120px;
  z-index: 1;
}

.lineage-node.source {
  border-left: 4px solid #2563eb;
}

.lineage-node.target {
  border-left: 4px solid #10b981;
}

.node-title {
  font-weight: 600;
  color: #1f2937;
  font-size: 14px;
}

.node-table {
  font-size: 12px;
  color: #6b7280;
  margin-top: 4px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #f3f4f6;
}

.detail-item.full {
  flex-direction: column;
  gap: 8px;
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-item .label {
  font-size: 13px;
  color: #6b7280;
}

.detail-item .value {
  font-size: 13px;
  color: #1f2937;
  font-weight: 500;
}

.detail-item .value.highlight {
  color: #2563eb;
}

.detail-item .value.status {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
}

.detail-item .value.status.normal {
  background: #d1fae5;
  color: #065f46;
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

.audit-table tr:last-child td {
  border-bottom: none;
}
</style>