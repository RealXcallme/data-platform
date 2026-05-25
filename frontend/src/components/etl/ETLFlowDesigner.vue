<template>
  <div class="main-container">
    <div class="sidebar">
      <div class="sidebar-section">
        <div class="sidebar-title">可用节点</div>
        <div 
          v-for="node in availableNodeTypes" 
          :key="node.type" 
          class="sidebar-menu-item" 
          draggable="true"
          @dragstart="handleDragStart($event, node.type)"
        >
          <i>{{ node.icon }}</i>
          {{ node.name }}
        </div>
      </div>
    </div>
    <div class="main-content">
      <div class="page-header">
        <h1 class="page-title">ETL流程设计器</h1>
        <p class="page-subtitle">拖拽节点构建数据清洗流程</p>
      </div>
      <div class="filter-panel">
        <el-form label-width="120px">
          <el-form-item label="流程名称">
            <el-input v-model="flowName" placeholder="请输入流程名称" />
          </el-form-item>
          <el-form-item label="数据源">
            <el-select v-model="selectedDataSource" placeholder="请选择数据源">
              <el-option label="MySQL数据库" value="mysql" />
              <el-option label="PostgreSQL" value="pg" />
              <el-option label="CSV文件" value="csv" />
            </el-select>
          </el-form-item>
        </el-form>
      </div>
      <div ref="canvasRef" class="canvas">
        <div 
          v-for="node in g_etl_flow_nodes" 
          :key="node.id" 
          class="node-element"
          :style="{
            left: `${node.position.x}px`,
            top: `${node.position.y}px`
          }"
          @mousedown="startDrag(node, $event)"
          @dragstart="nodeDragStart"
        >
          <span class="drag-handle">≡</span>
          <span>{{ node.typeName }}</span>
        </div>
      </div>
      <el-drawer
        v-model="g_drawer_visible"
        title="节点配置"
        direction="rtl"
        :before-close="handleDrawerClose"
        size="40%"
      >
        <div class="drawer-config">
          <el-form :model="g_current_config" label-width="120px" size="small">
            <template v-if="g_selected_node?.type === 'source'">
              <el-form-item label="数据源类型">
                <el-select v-model="g_current_config.dataSourceType" @change="handleSourceTypeChange">
                  <el-option label="MySQL" value="mysql" />
                  <el-option label="PostgreSQL" value="pg" />
                  <el-option label="CSV文件" value="csv" />
                </el-select>
              </el-form-item>
              <el-form-item label="主机地址" prop="host">
                <el-input v-model="g_current_config.host" />
              </el-form-item>
              <el-form-item label="端口" prop="port">
                <el-input v-model="g_current_config.port" type="number" min="1" max="65535" />
              </el-form-item>
              <el-form-item label="数据库名称" prop="database">
                <el-input v-model="g_current_config.database" />
              </el-form-item>
              <el-form-item label="用户名" prop="username">
                <el-input v-model="g_current_config.username" />
              </el-form-item>
              <el-form-item label="密码" prop="password">
                <el-input v-model="g_current_config.password" type="password" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="testConnection">测试连接</el-button>
              </el-form-item>
              <el-form-item label="可用字段">
                <el-select v-model="g_current_config.selectedColumns" multiple>
                  <el-option 
                    v-for="col in g_current_config.columns" 
                    :key="col" 
                    :label="col" 
                    :value="col"
                  />
                </el-select>
              </el-form-item>
            </template>
            <template v-else-if="g_selected_node?.type === 'deduplicate'">
              <el-form-item label="去重字段">
                <el-select v-model="g_current_config.fields" multiple>
                  <el-option 
                    v-for="col in g_source_columns" 
                    :key="col" 
                    :label="col" 
                    :value="col"
                  />
                </el-select>
              </el-form-item>
              <el-form-item label="保留策略">
                <el-radio-group v-model="g_current_config.retainStrategy">
                  <el-radio label="first">保留第一条</el-radio>
                  <el-radio label="last">保留最后一条</el-radio>
                  <el-radio label="random">随机保留</el-radio>
                </el-radio-group>
              </el-form-item>
            </template>
            <template v-else-if="g_selected_node?.type === 'fill_missing'">
              <el-form-item label="处理字段">
                <el-select v-model="g_current_config.columns" multiple>
                  <el-option 
                    v-for="col in g_source_columns" 
                    :key="col" 
                    :label="col" 
                    :value="col"
                  />
                </el-select>
              </el-form-item>
              <el-form-item label="填充策略">
                <el-select v-model="g_current_config.strategy">
                  <el-option label="常量值" value="constant" />
                  <el-option label="均值" value="mean" />
                  <el-option label="中位数" value="median" />
                  <el-option label="前值" value="previous" />
                  <el-option label="插值法" value="interpolate" />
                </el-select>
              </el-form-item>
              <el-form-item label="填充值" v-if="g_current_config.strategy === 'constant'">
                <el-input v-model="g_current_config.value" type="number" />
              </el-form-item>
              <el-form-item label="最大连续空值" v-if="g_current_config.strategy === 'interpolate'">
                <el-input v-model="g_current_config.maxGap" type="number" min="1" max="100" />
              </el-form-item>
            </template>
            <template v-else-if="g_selected_node?.type === 'format_convert'">
              <el-form-item label="源字段">
                <el-select v-model="g_current_config.sourceField">
                  <el-option 
                    v-for="col in g_source_columns" 
                    :key="col" 
                    :label="col" 
                    :value="col"
                  />
                </el-select>
              </el-form-item>
              <el-form-item label="目标字段">
                <el-input v-model="g_current_config.targetField" />
              </el-form-item>
              <el-form-item label="转换类型">
                <el-select v-model="g_current_config.formatType">
                  <el-option label="日期格式转换" value="date_format" />
                  <el-option label="数值类型转换" value="number_type" />
                  <el-option label="字符串大小写转换" value="string_case" />
                  <el-option label="JSON解析" value="json_parse" />
                </el-select>
              </el-form-item>
              <el-form-item label="目标格式" v-if="g_current_config.formatType === 'date_format'">
                <el-input v-model="g_current_config.dateFormat" placeholder="例如: YYYY-MM-DD" />
              </el-form-item>
              <el-form-item label="精度" v-if="g_current_config.formatType === 'number_type'">
                <el-input v-model="g_current_config.precision" type="number" min="0" max="10" />
              </el-form-item>
            </template>
            <template v-else-if="g_selected_node?.type === 'field_mapping'">
              <el-table :data="g_current_config.mappings" style="width: 100%">
                <el-table-column prop="source" label="源字段" width="180">
                  <template #default="{ row }">
                    <el-select v-model="row.source">
                      <el-option 
                        v-for="col in g_source_columns" 
                        :key="col" 
                        :label="col" 
                        :value="col"
                      />
                    </el-select>
                  </template>
                </el-table-column>
                <el-table-column prop="target" label="目标字段" width="180">
                  <template #default="{ row }">
                    <el-input v-model="row.target" />
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="80">
                  <template #default="{ row }">
                    <el-button type="danger" size="small" @click="removeMapping(row)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
              <el-button type="success" @click="addMapping">添加映射</el-button>
            </template>
          </el-form>
          <div style="text-align: right; margin-top: 20px">
            <el-button @click="g_drawer_visible = false">取消</el-button>
            <el-button type="primary" @click="saveConfig">保存配置</el-button>
          </div>
        </div>
      </el-drawer>
    </div>
  </div>
</template>
<script setup>
import { ref, onMounted } from 'vue';
import { ElMessage, ElSelect, ElOption, ElInput, ElButton, ElForm, ElFormItem, ElTable, ElTableColumn, ElRadioGroup, ElRadio } from 'element-plus';
const availableNodeTypes = [
  { name: '数据源', type: 'source', icon: '📊' },
  { name: '去重', type: 'deduplicate', icon: '🧩' },
  { name: '缺失填充', type: 'fill_missing', icon: '🔍' },
  { name: '格式转换', type: 'format_convert', icon: '⚙️' },
  { name: '字段映射', type: 'field_mapping', icon: '🔗' }
];
const g_etl_flow_nodes = ref([]);
const g_selected_node = ref(null);
const g_drawer_visible = ref(false);
const g_current_config = ref({});
const flowName = ref('默认清洗流程');
const selectedDataSource = ref('mysql');
const g_source_columns = ref([]);
const canvasRef = ref(null);
function generateNodeId() {
  return `etl-node-${Date.now()}-${Math.floor(Math.random() * 1000000)}`;
}
function getDefaultConfig(nodeType) {
  switch (nodeType) {
    case 'source':
      return {
        dataSourceType: 'mysql',
        host: '192.168.1.100',
        port: 3306,
        database: 'sales_data',
        username: 'admin',
        password: 'SecurePass123!',
        columns: ['product_id', 'sale_date', 'amount', 'customer_id'],
        selectedColumns: ['product_id', 'sale_date']
      };
    case 'deduplicate':
      return { 
        fields: ['product_id', 'customer_id'], 
        retainStrategy: 'first'
      };
    case 'fill_missing':
      return {
        columns: ['amount'],
        strategy: 'mean',
        value: 0,
        maxGap: 3
      };
    case 'format_convert':
      return {
        sourceField: 'sale_date',
        targetField: 'formatted_date',
        formatType: 'date_format',
        dateFormat: 'YYYY-MM-DD'
      };
    case 'field_mapping':
      return {
        mappings: [
          { source: 'product_id', target: 'prod_id' },
          { source: 'customer_id', target: 'cust_id' }
        ]
      };
    default:
      return {};
  }
}
function handleDragStart(e, nodeType) {
  e.dataTransfer.setData('nodeType', nodeType);
}
function onDragOver(e) {
  e.preventDefault();
}
function onDrop(e) {
  e.preventDefault();
  const nodeType = e.dataTransfer.getData('nodeType');
  const rect = canvasRef.value.getBoundingClientRect();
  const x = e.clientX - rect.left;
  const y = e.clientY - rect.top;
  const newNode = {
    id: generateNodeId(),
    type: nodeType,
    typeName: availableNodeTypes.find(n => n.type === nodeType).name,
    position: { x, y },
    config: getDefaultConfig(nodeType)
  };
  g_etl_flow_nodes.value.push(newNode);
  g_selected_node.value = newNode;
  g_current_config.value = JSON.parse(JSON.stringify(newNode.config));
  g_drawer_visible.value = true;
}
function selectNode(node) {
  g_selected_node.value = node;
  g_current_config.value = JSON.parse(JSON.stringify(node.config));
  g_drawer_visible.value = true;
}
function testConnection() {
  if (!g_current_config.value.host || !g_current_config.value.database) {
    ElMessage.error('主机和数据库名称不能为空');
    return;
  }
  ElMessage.success('连接成功');
  if (g_current_config.value.dataSourceType === 'mysql') {
    g_current_config.value.columns = [
      'product_id', 'sale_date', 'amount', 'customer_id', 'region',
      'discount_rate', 'is_active', 'purchase_count'
    ];
  } else if (g_current_config.value.dataSourceType === 'csv') {
    g_current_config.value.columns = [
      'item_code', 'transaction_date', 'quantity', 'total_price', 
      'store_location', 'payment_method'
    ];
  }
  g_source_columns.value = [...g_current_config.value.columns];
}
function addMapping() {
  g_current_config.value.mappings.push({ source: '', target: '' });
}
function removeMapping(mapping) {
  const index = g_current_config.value.mappings.indexOf(mapping);
  if (index !== -1) {
    g_current_config.value.mappings.splice(index, 1);
  }
}
function saveConfig() {
  if (!g_selected_node.value) return;
  if (g_selected_node.value.type === 'source') {
    if (!g_current_config.value.host || !g_current_config.value.database) {
      ElMessage.error('数据源配置不完整');
      return;
    }
  }
  if (g_selected_node.value.type === 'fill_missing' && 
      g_current_config.value.strategy === 'constant' && 
      isNaN(g_current_config.value.value)) {
    ElMessage.error('常量填充值必须为数字');
    return;
  }
  if (g_selected_node.value.type === 'format_convert' && 
      g_current_config.value.formatType === 'date_format' && 
      !g_current_config.value.dateFormat) {
    ElMessage.error('日期格式不能为空');
    return;
  }
  Object.assign(g_selected_node.value.config, g_current_config.value);
  ElMessage.success('配置已保存');
}
function startDrag(node, e) {
  node.dragging = true;
  const rect = e.currentTarget.getBoundingClientRect();
  node.dragOffsetX = e.clientX - rect.left;
  node.dragOffsetY = e.clientY - rect.top;
  document.addEventListener('mousemove', moveNode);
  document.addEventListener('mouseup', stopDrag);
}
function moveNode(e) {
  if (!g_selected_node?.value?.dragging) return;
  const canvasRect = canvasRef.value.getBoundingClientRect();
  g_selected_node.value.position.x = e.clientX - canvasRect.left - g_selected_node.value.dragOffsetX;
  g_selected_node.value.position.y = e.clientY - canvasRect.top - g_selected_node.value.dragOffsetY;
}
function stopDrag() {
  if (g_selected_node.value) {
    g_selected_node.value.dragging = false;
  }
  document.removeEventListener('mousemove', moveNode);
  document.removeEventListener('mouseup', stopDrag);
}
function handleDrawerClose(done) {
  if (g_selected_node.value) {
    Object.assign(g_selected_node.value.config, g_current_config.value);
  }
  done();
}
onMounted(() => {
  const initialNode = {
    id: generateNodeId(),
    type: 'source',
    typeName: '数据源',
    position: { x: 200, y: 150 },
    config: getDefaultConfig('source')
  };
  g_etl_flow_nodes.value.push(initialNode);
  g_selected_node.value = initialNode;
  g_current_config.value = JSON.parse(JSON.stringify(initialNode.config));
  g_source_columns.value = [...initialNode.config.columns];
});
</script>
<style scoped>
.top-navbar {
  background: linear-gradient(135deg, #1e40af 0%, #2563eb 100%);
  height: 70px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 30px;
  box-shadow: 0 2px 12px rgba(30,64,175,0.15);
  position: sticky;
  top: 0;
  z-index: 100;
}
.navbar-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  color: white;
  font-size: 18px;
  font-weight: 700;
  text-decoration: none;
}
.navbar-menu {
  display: flex;
  gap: 25px;
  flex: 1;
  margin-left: 50px;
}
.navbar-menu a {
  color: rgba(255,255,255,0.9);
  text-decoration: none;
  font-size: 14px;
  transition: color 0.3s;
}
.navbar-menu a:hover { color: white; }
.navbar-user {
  display: flex;
  align-items: center;
  gap: 12px;
  color: white;
  font-size: 14px;
}
.main-container {
  display: flex;
  height: calc(100vh - 70px);
}
.sidebar {
  width: 240px;
  background: white;
  border-right: 1px solid #e2e8f0;
  overflow-y: auto;
  padding-top: 20px;
}
.sidebar-section {
  padding: 0 12px;
  margin-bottom: 25px;
}
.sidebar-title {
  font-size: 11px;
  font-weight: 700;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  padding: 0 12px;
  margin-bottom: 10px;
}
.sidebar-menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  margin-bottom: 5px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s;
  color: #475569;
  text-decoration: none;
  font-size: 14px;
  border-left: 3px solid transparent;
}
.sidebar-menu-item:hover {
  background: #f1f5f9;
  color: #1e40af;
}
.sidebar-menu-item.active {
  background: #dbeafe;
  color: #1e40af;
  font-weight: 600;
  border-left-color: #1e40af;
}
.sidebar-menu-item i { 
  width: 18px; 
  text-align: center;
  font-size: 16px;
}
.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 30px;
  background: #f8fafc;
}
.page-header { 
  margin-bottom: 25px;
}
.page-title { 
  font-size: 28px; 
  font-weight: 700; 
  margin-bottom: 5px; 
}
.page-subtitle { 
  font-size: 14px; 
  color: #64748b; 
}
.filter-panel {
  background: white;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 25px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.08);
  border: 1px solid #e2e8f0;
}
.canvas {
  position: relative;
  width: 100%;
  height: 500px;
  background: #f9fafb;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 20px;
}
.node-element {
  position: absolute;
  width: 150px;
  height: 40px;
  background: #dbeafe;
  border: 1px solid #3b82f6;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: move;
  user-select: none;
  z-index: 10;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}
.drag-handle {
  cursor: grab;
  margin-right: 8px;
  font-weight: bold;
  color: #1e40af;
}
.drawer-config {
  padding: 20px;
}
</style>