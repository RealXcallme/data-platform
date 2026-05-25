<template>
  <div class="page-container">
    <h1 class="page-title">清洗流程设计</h1>
    <p class="page-subtitle">可视化ETL数据清洗 - 拖拽配置您的数据转换流程</p>

    <div class="flow-design-layout">
      <div class="node-library">
        <h3 class="library-title">节点库</h3>
        <div class="node-items">
          <div 
            v-for="node in nodeList" 
            :key="node.id" 
            class="node-item"
            draggable="true"
            @dragstart="handleDragStart($event, node)"
          >
            {{ node.name }}
          </div>
        </div>
      </div>

      <div 
        class="flow-canvas"
        @dragover.prevent
        @drop="handleDrop"
      >
        <div v-if="!droppedNodes.length" class="canvas-placeholder">
          在此处拖拽节点开始设计流程
        </div>
        <div 
          v-for="(node, index) in droppedNodes" 
          :key="index"
          class="canvas-node"
          :style="{ top: node.y + 'px', left: node.x + 'px' }"
        >
          {{ node.name }}
          <button class="node-remove" @click="removeNode(index)">×</button>
        </div>
      </div>

      <div class="node-params">
        <h3 class="params-title">节点参数</h3>
        <p class="params-hint">请选择或拖拽一个节点进行配置</p>
        <div v-if="selectedNode" class="params-content">
          <div class="param-item">
            <label>节点名称</label>
            <input v-model="selectedNode.name" type="text" class="form-control" />
          </div>
          <div class="param-item">
            <label>配置参数</label>
            <textarea class="form-control" rows="4"></textarea>
          </div>
        </div>
        <div class="params-actions">
          <button class="btn btn-secondary">取消</button>
          <button class="btn btn-primary">保存流程</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

const nodeList = [
  { id: 1, name: '去重' },
  { id: 2, name: '缺失填充' },
  { id: 3, name: '格式转换' },
  { id: 4, name: '字段映射' },
  { id: 5, name: '条件分支' },
  { id: 6, name: '数据预览' }
]

const droppedNodes = ref([])
const selectedNode = ref(null)

const handleDragStart = (event, node) => {
  event.dataTransfer.setData('node', JSON.stringify(node))
}

const handleDrop = (event) => {
  const nodeData = event.dataTransfer.getData('node')
  if (nodeData) {
    const node = JSON.parse(nodeData)
    const rect = event.currentTarget.getBoundingClientRect()
    droppedNodes.value.push({
      ...node,
      x: event.clientX - rect.left - 60,
      y: event.clientY - rect.top - 20
    })
  }
}

const removeNode = (index) => {
  droppedNodes.value.splice(index, 1)
}
</script>

<style scoped>
.page-container {
  padding: 24px;
  height: calc(100vh - 60px);
  display: flex;
  flex-direction: column;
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

.flow-design-layout {
  flex: 1;
  display: flex;
  gap: 20px;
  min-height: 0;
}

.node-library {
  width: 200px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  padding: 16px;
  overflow-y: auto;
}

.library-title {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e5e7eb;
}

.node-items {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.node-item {
  padding: 12px 16px;
  background: #eff6ff;
  border: 1px solid #dbeafe;
  border-radius: 6px;
  color: #2563eb;
  font-size: 14px;
  cursor: grab;
  transition: all 0.2s;
}

.node-item:hover {
  background: #dbeafe;
}

.node-item:active {
  cursor: grabbing;
}

.flow-canvas {
  flex: 1;
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  border: 2px dashed #e5e7eb;
  position: relative;
  overflow: auto;
}

.canvas-placeholder {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: #9ca3af;
  font-size: 14px;
}

.canvas-node {
  position: absolute;
  padding: 10px 20px;
  background: #2563eb;
  color: white;
  border-radius: 6px;
  font-size: 13px;
  cursor: move;
  display: flex;
  align-items: center;
  gap: 8px;
}

.node-remove {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  font-size: 14px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
}

.node-remove:hover {
  background: rgba(255, 255, 255, 0.3);
}

.node-params {
  width: 280px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  padding: 16px;
  display: flex;
  flex-direction: column;
}

.params-title {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e5e7eb;
}

.params-hint {
  color: #9ca3af;
  font-size: 13px;
}

.params-content {
  margin-top: 16px;
}

.param-item {
  margin-bottom: 16px;
}

.param-item label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #374151;
  margin-bottom: 8px;
}

.form-control {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 13px;
}

.params-actions {
  margin-top: auto;
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  padding-top: 16px;
  border-top: 1px solid #e5e7eb;
}

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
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