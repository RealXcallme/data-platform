<template>
  <div class="page-container">
    <div class="page-header">
      <h1>可视化分析</h1>
      <p>分析看板 > 编辑模式 - 拖拽组件布局</p>
    </div>

    <div class="editor-header">
      <div class="editor-title">
        <span>编辑看板:</span>
        <span class="board-name">[我的分析看板]</span>
      </div>
      <div class="editor-actions">
        <button class="btn btn-success">发布</button>
        <button class="btn btn-warning">保存草稿</button>
        <button class="btn btn-outline">撤销</button>
        <button class="btn btn-outline">重做</button>
        <button class="btn btn-outline">预览</button>
      </div>
    </div>

    <div class="editor-container">
      <div class="component-library">
        <h3>组件库</h3>
        <div class="component-list">
          <div class="component-item">折线图</div>
          <div class="component-item">折线图</div>
          <div class="component-item">热力图</div>
          <div class="component-item">地理围栏</div>
          <div class="component-item">柱状图</div>
          <div class="component-item">数据表格</div>
        </div>
      </div>

      <div class="canvas-area">
        <div class="grid-canvas">
          <div class="grid-item chart-item">
            <div class="chart-header">折线图示例</div>
            <div class="chart-content">
              <div class="chart-placeholder"></div>
            </div>
          </div>
          <div class="grid-item map-item">
            <div class="chart-header">地理围栏示例</div>
            <div class="chart-content">
              <div class="map-placeholder">地图占位符</div>
            </div>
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
  margin-bottom: 20px;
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

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  padding: 16px 24px;
  border-radius: 8px;
  margin-bottom: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.editor-title {
  font-size: 14px;
  color: #374151;
}

.board-name {
  font-weight: 600;
  color: #2563eb;
}

.editor-actions {
  display: flex;
  gap: 10px;
}

.btn {
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  border: none;
  transition: all 0.3s;
}

.btn-success {
  background: #10b981;
  color: white;
}

.btn-success:hover {
  background: #059669;
}

.btn-warning {
  background: #f59e0b;
  color: white;
}

.btn-warning:hover {
  background: #d97706;
}

.btn-outline {
  background: white;
  color: #374151;
  border: 1px solid #e5e7eb;
}

.btn-outline:hover {
  background: #f3f4f6;
}

.editor-container {
  display: flex;
  gap: 20px;
}

.component-library {
  width: 200px;
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.component-library h3 {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 16px 0;
}

.component-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.component-item {
  padding: 12px;
  background: #f9fafb;
  border-radius: 6px;
  text-align: center;
  font-size: 13px;
  color: #374151;
  cursor: grab;
  transition: all 0.3s;
}

.component-item:hover {
  background: #eff6ff;
  color: #2563eb;
}

.canvas-area {
  flex: 1;
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.grid-canvas {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  grid-template-rows: repeat(12, 1fr);
  gap: 16px;
  min-height: 500px;
  background-image: 
    linear-gradient(rgba(0,0,0,0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0,0,0,0.03) 1px, transparent 1px);
  background-size: 40px 40px;
  padding: 16px;
}

.grid-item {
  background: white;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  overflow: hidden;
}

.chart-item {
  grid-column: span 5;
  grid-row: span 6;
}

.map-item {
  grid-column: span 7;
  grid-row: span 8;
}

.chart-header {
  padding: 12px 16px;
  background: #f9fafb;
  border-bottom: 1px solid #e5e7eb;
  font-size: 13px;
  font-weight: 500;
  color: #374151;
}

.chart-content {
  padding: 16px;
  height: calc(100% - 46px);
  display: flex;
  align-items: center;
  justify-content: center;
}

.chart-placeholder {
  width: 100%;
  height: 150px;
  background: #f3f4f6;
  border-radius: 6px;
}

.map-placeholder {
  width: 100%;
  height: 200px;
  background: #f3f4f6;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  font-size: 14px;
}
</style>