<template>
  <div class="dependency-orchestration">
    <div class="node-panel">
      <div v-for="task in taskList" :key="task.id" 
           draggable="true"
           @dragstart="handleDragStart(task)"
           class="task-node">
        {{ task.name }}
      </div>
    </div>
    <div class="canvas" ref="canvasRef" @drop="handleDrop" @dragover="handleDragOver">
      <div v-for="node in nodes" :key="node.id" 
           class="node"
           :style="{ left: node.x + 'px', top: node.y + 'px' }"
           @mousedown="handleNodeMouseDown(node)">
        {{ node.name }}
        <button @click="removeNode(node)">X</button>
      </div>
      <svg class="connection-svg" width="100%" height="100%">
        <g>
          <path v-for="(link, index) in links" :key="index" 
                :d="`M ${link.sourceX} ${link.sourceY} L ${link.targetX} ${link.targetY}`"
                stroke="#3498db" stroke-width="2" fill="none"/>
          <path v-if="activeLink" 
                :d="`M ${activeLink.sourceX} ${activeLink.sourceY} L ${activeLink.targetX} ${activeLink.targetY}`"
                stroke="#3498db" stroke-width="2" stroke-dasharray="5,5" fill="none"/>
        </g>
      </svg>
    </div>
    <div class="controls">
      <el-button @click="detectCycles">检测环路</el-button>
      <el-button @click="calculateCriticalPath">显示关键路径</el-button>
      <el-button @click="saveDependencies">保存配置</el-button>
    </div>
  </div>
</template>
<script setup>
import { ref, onMounted } from 'vue';
import { ElButton } from 'element-plus';
const taskList = ref([
  { id: 't1', name: '数据清洗', type: 'ETL' },
  { id: 't2', name: '数据聚合', type: 'Aggregation' },
  { id: 't3', name: '风险分析', type: 'Modeling' },
  { id: 't4', name: '报表生成', type: 'Reporting' }
]);
const nodes = ref([]);
const links = ref([]);
const activeLink = ref(null);
const canvasRef = ref(null);
const dependencyGraph = ref({});
onMounted(() => {
  nodes.value = [
    { id: 't1', name: '数据清洗', x: 100, y: 100 },
    { id: 't2', name: '数据聚合', x: 300, y: 100 },
    { id: 't3', name: '风险分析', x: 100, y: 300 },
    { id: 't4', name: '报表生成', x: 300, y: 300 }
  ];
});
const handleDragStart = (task) => {
  event.dataTransfer.setData('task', JSON.stringify(task));
};
const handleDragOver = (event) => {
  event.preventDefault();
};
const handleDrop = (event) => {
  event.preventDefault();
  const taskData = event.dataTransfer.getData('task');
  if (!taskData) return;
  const task = JSON.parse(taskData);
  const rect = canvasRef.value.getBoundingClientRect();
  const x = event.clientX - rect.left;
  const y = event.clientY - rect.top;
  nodes.value.push({
    ...task,
    x,
    y
  });
};
const handleNodeMouseDown = (node) => {
  activeLink.value = {
    sourceX: node.x + 60,
    sourceY: node.y + 20,
    targetX: node.x + 60,
    targetY: node.y + 20
  };
  const canvasRect = canvasRef.value.getBoundingClientRect();
  const handleMouseMove = (e) => {
    activeLink.value.targetX = e.clientX - canvasRect.left;
    activeLink.value.targetY = e.clientY - canvasRect.top;
  };
  const handleMouseUp = (e) => {
    const targetNode = findNodeAtPosition(e.clientX, e.clientY);
    if (targetNode && targetNode.id !== node.id) {
      links.value.push({
        source: node.id,
        target: targetNode.id,
        sourceX: node.x + 60,
        sourceY: node.y + 20,
        targetX: targetNode.x + 60,
        targetY: targetNode.y + 20
      });
      updateDependencyGraph(node.id, targetNode.id);
    }
    document.removeEventListener('mousemove', handleMouseMove);
    document.removeEventListener('mouseup', handleMouseUp);
    activeLink.value = null;
  };
  document.addEventListener('mousemove', handleMouseMove);
  document.addEventListener('mouseup', handleMouseUp);
};
const findNodeAtPosition = (clientX, clientY) => {
  const canvasRect = canvasRef.value.getBoundingClientRect();
  const x = clientX - canvasRect.left;
  const y = clientY - canvasRect.top;
  for (const node of nodes.value) {
    const left = node.x;
    const top = node.y;
    const right = left + 120;
    const bottom = top + 40;
    if (x >= left && x <= right && y >= top && y <= bottom) {
      return node;
    }
  }
  return null;
};
const updateDependencyGraph = (source, target) => {
  if (!dependencyGraph.value[source]) {
    dependencyGraph.value[source] = [];
  }
  dependencyGraph.value[source].push(target);
};
const detectCycles = () => {
  const visited = new Set();
  const recStack = new Set();
  let hasCycle = false;
  const dfs = (node) => {
    visited.add(node);
    recStack.add(node);
    const neighbors = dependencyGraph.value[node] || [];
    for (const neighbor of neighbors) {
      if (!visited.has(neighbor)) {
        if (dfs(neighbor)) {
          hasCycle = true;
          return true;
        }
      } else if (recStack.has(neighbor)) {
        hasCycle = true;
        return true;
      }
    }
    recStack.delete(node);
    return false;
  };
  for (const node in dependencyGraph.value) {
    if (!visited.has(node)) {
      if (dfs(node)) {
        break;
      }
    }
  }
  if (hasCycle) {
    alert('检测到环路！请调整依赖关系。');
  } else {
    alert('无环路，依赖有效！');
  }
};
const calculateCriticalPath = () => {
  const allNodes = new Set();
  for (const source in dependencyGraph.value) {
    allNodes.add(source);
    for (const target of dependencyGraph.value[source]) {
      allNodes.add(target);
    }
  }
  const inDegree = {};
  for (const node of allNodes) {
    inDegree[node] = 0;
  }
  for (const source in dependencyGraph.value) {
    for (const target of dependencyGraph.value[source]) {
      inDegree[target] = (inDegree[target] || 0) + 1;
    }
  }
  const queue = [];
  for (const node of allNodes) {
    if (inDegree[node] === 0) {
      queue.push(node);
    }
  }
  const topoOrder = [];
  while (queue.length > 0) {
    const node = queue.shift();
    topoOrder.push(node);
    for (const neighbor of dependencyGraph.value[node] || []) {
      inDegree[neighbor]--;
      if (inDegree[neighbor] === 0) {
        queue.push(neighbor);
      }
    }
  }
  if (topoOrder.length !== allNodes.size) {
    alert('存在环路，无法计算关键路径');
    return;
  }
  const earliestStart = {};
  for (const node of topoOrder) {
    earliestStart[node] = 0;
    for (const source in dependencyGraph.value) {
      if (dependencyGraph.value[source].includes(node)) {
        if (earliestStart[source] + 1 > earliestStart[node]) {
          earliestStart[node] = earliestStart[source] + 1;
        }
      }
    }
  }
  const latestStart = {};
  const maxTime = Math.max(...Object.values(earliestStart));
  for (const node of allNodes) {
    latestStart[node] = maxTime;
  }
  for (let i = topoOrder.length - 1; i >= 0; i--) {
    const node = topoOrder[i];
    for (const target of dependencyGraph.value[node] || []) {
      if (latestStart[target] - 1 < latestStart[node]) {
        latestStart[node] = latestStart[target] - 1;
      }
    }
  }
  const criticalPath = [];
  for (const node of allNodes) {
    if (earliestStart[node] === latestStart[node]) {
      criticalPath.push(node);
    }
  }
  alert(`关键路径节点: ${criticalPath.join(', ')}`);
};
const removeNode = (node) => {
  nodes.value = nodes.value.filter(n => n.id !== node.id);
  links.value = links.value.filter(link => 
    link.source !== node.id && link.target !== node.id
  );
  if (dependencyGraph.value[node.id]) {
    delete dependencyGraph.value[node.id];
  }
  for (const source in dependencyGraph.value) {
    dependencyGraph.value[source] = dependencyGraph.value[source].filter(
      target => target !== node.id
    );
  }
};
const saveDependencies = () => {
  console.log('保存配置:', {
    nodes: nodes.value,
    links: links.value
  });
  alert('配置已保存！');
};
</script>
<style scoped>
.dependency-orchestration {
  display: flex;
  height: 100%;
}
.node-panel {
  width: 200px;
  background: #f8fafc;
  border-right: 1px solid #e2e8f0;
  padding: 15px;
  overflow-y: auto;
}
.task-node {
  padding: 10px;
  margin: 5px 0;
  background: white;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  cursor: move;
  user-select: none;
}
.canvas {
  flex: 1;
  position: relative;
  background: #fff;
  min-height: 600px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  overflow: hidden;
  padding: 20px;
}
.node {
  position: absolute;
  width: 120px;
  height: 40px;
  background: #3498db;
  color: white;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: move;
  z-index: 10;
}
.connection-svg {
  position: absolute;
  top: 0;
  left: 0;
  pointer-events: none;
  z-index: 5;
}
.controls {
  margin-top: 20px;
  display: flex;
  gap: 10px;
}
</style>