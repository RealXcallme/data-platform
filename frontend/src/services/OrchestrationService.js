import api from '../utils/api';

const PERMISSION_CACHE_EXPIRY = 300000; // 5分钟缓存有效期
const TOPOLOGY_MAX_NODES = 500; // 拓扑最大节点限制
const CHAIN_ANALYSIS_THRESHOLD = 3000; // 链路分析延迟阈值(ms)
const g_globalSnapshotMap = new Map();
const g_topologyValidationConfig = {
  requiredNodeTypes: ['source', 'transform', 'sink'],
  maxEdgeCount: 1000
};

/**
 * 拓扑结构校验服务
 * @param {Object} topologyData - 包含nodes和edges的拓扑数据
 * @returns {Promise<Object>} 校验结果对象
 */
export async function validateTopology(topologyData) {
  // 检查基础字段完整性
  if (!topologyData.nodes || !Array.isArray(topologyData.nodes)) {
    throw new Error('拓扑数据缺少nodes数组');
  }
  if (!topologyData.edges || !Array.isArray(topologyData.edges)) {
    throw new Error('拓扑数据缺少edges数组');
  }
  // 节点ID唯一性校验
  const nodeIds = new Set();
  for (const node of topologyData.nodes) {
    if (!node.id) throw new Error(`节点缺少ID: ${JSON.stringify(node)}`);
    if (nodeIds.has(node.id)) throw new Error(`重复节点ID: ${node.id}`);
    nodeIds.add(node.id);
    // 验证节点类型是否合法
    if (!g_topologyValidationConfig.requiredNodeTypes.includes(node.type)) {
      throw new Error(`非法节点类型: ${node.type}, 允许类型: ${g_topologyValidationConfig.requiredNodeTypes.join(',')}`);
    }
  }
  // 边关系校验
  for (const edge of topologyData.edges) {
    if (!nodeIds.has(edge.source)) throw new Error(`无效源节点: ${edge.source}`);
    if (!nodeIds.has(edge.target)) throw new Error(`无效目标节点: ${edge.target}`);
    if (edge.source === edge.target) throw new Error(`自环边不允许: ${edge.source}`);
  }
  // 节点数量安全检查
  if (topologyData.nodes.length > TOPOLOGY_MAX_NODES) {
    throw new Error(`节点数量超出限制 (${TOPOLOGY_MAX_NODES})`);
  }
  // 发起后端深度校验
  try {
    const response = await api.post('/orchestration/topology/validate', topologyData);
    return {
      isValid: response.valid,
      warnings: response.warnings || [],
      errors: response.errors || []
    };
  } catch (error) {
    console.error('拓扑校验服务异常:', error.response?.data || error.message);
    throw new Error('拓扑校验服务不可用');
  }
}

/**
 * 资源权限动态检查
 * @param {string} userId - 用户ID
 * @param {string} resourceId - 资源标识
 * @param {string} action - 操作类型 (read/write/delete)
 * @returns {Promise<boolean>} 权限检查结果
 */
export async function checkResourcePermission(userId, resourceId, action) {
  const cacheKey = `perm_${userId}_${resourceId}_${action}`;
  const cachedData = g_globalSnapshotMap.get(cacheKey);
  
  if (cachedData && Date.now() - cachedData.timestamp < PERMISSION_CACHE_EXPIRY) {
    return cachedData.allowed;
  }
  
  try {
    const response = await api.post('/orchestration/permissions/check', {
      user_id: userId,
      resource_id: resourceId,
      action: action
    });
    
    const result = response.allowed || false;
    g_globalSnapshotMap.set(cacheKey, {
      allowed: result,
      timestamp: Date.now()
    });
    
    return result;
  } catch (error) {
    console.error(`权限检查失败 [${resourceId}/${action}]:`, error.message);
    return false;
  }
}

/**
 * 执行拓扑编排任务
 * @param {Object} executionConfig - 执行配置
 * @returns {Promise<Object>} 执行结果
 */
export async function executeTopology(executionConfig) {
  try {
    const payload = {
      topology_id: executionConfig.topologyId,
      execution_mode: executionConfig.executionMode || 'manual',
      parameters: executionConfig.parameters || {},
      resource_limits: executionConfig.resourceLimits || {
        cpu: '1.0',
        memory: '2GB',
        timeout: 3600
      },
      notification_config: executionConfig.notificationConfig || {
        on_success: true,
        on_failure: true,
        channels: ['email']
      }
    };
    
    const response = await api.post('/orchestration/topologies/execute', payload);
    return {
      execution_id: response.execution_id,
      status: response.status,
      started_at: response.started_at,
      estimated_duration: response.estimated_duration,
      watch_url: response.watch_url
    };
  } catch (error) {
    console.error('拓扑执行失败:', error.response?.data || error.message);
    throw new Error('拓扑执行服务异常');
  }
}

/**
 * 获取执行历史记录
 * @param {Object} filterOptions - 过滤选项
 * @returns {Promise<Array>} 历史记录列表
 */
export async function getExecutionHistory(filterOptions = {}) {
  try {
    const params = new URLSearchParams();
    if (filterOptions.startDate) params.append('start_date', filterOptions.startDate);
    if (filterOptions.endDate) params.append('end_date', filterOptions.endDate);
    if (filterOptions.status) params.append('status', filterOptions.status);
    if (filterOptions.topologyId) params.append('topology_id', filterOptions.topologyId);
    if (filterOptions.limit) params.append('limit', filterOptions.limit.toString());
    
    const response = await api.get(`/orchestration/executions?${params.toString()}`);
    return (response.executions || []).map(exec => ({
      id: exec.id,
      topologyName: exec.topology_name,
      status: exec.status,
      startTime: exec.start_time,
      endTime: exec.end_time,
      duration: exec.duration_ms,
      triggeredBy: exec.triggered_by,
      resultUrl: exec.result_url
    }));
  } catch (error) {
    console.error('获取执行历史失败:', error.message);
    return [];
  }
}

/**
 * 保存拓扑结构
 * @param {Object} topologyData - 拓扑数据
 * @returns {Promise<Object>} 保存结果
 */
export async function saveTopology(topologyData) {
  try {
    const payload = {
      name: topologyData.name,
      description: topologyData.description,
      nodes: topologyData.nodes,
      edges: topologyData.edges,
      version: topologyData.version || 1,
      metadata: topologyData.metadata || {}
    };
    
    const response = topologyData.id 
      ? await api.put(`/orchestration/topologies/${topologyData.id}`, payload)
      : await api.post('/orchestration/topologies', payload);
      
    return {
      topologyId: response.topology_id || response.id,
      version: response.version,
      updatedAt: response.updated_at || response.created_at
    };
  } catch (error) {
    console.error('保存拓扑失败:', error.response?.data || error.message);
    throw new Error('拓扑保存服务异常');
  }
}

/**
 * 获取拓扑结构
 * @param {string} topologyId - 拓扑ID
 * @returns {Promise<Object>} 拓扑数据
 */
export async function getTopology(topologyId) {
  try {
    const response = await api.get(`/orchestration/topologies/${topologyId}`);
    return {
      id: response.id,
      name: response.name,
      description: response.description,
      nodes: response.nodes || [],
      edges: response.edges || [],
      version: response.version,
      createdAt: response.created_at,
      updatedAt: response.updated_at
    };
  } catch (error) {
    console.error(`获取拓扑失败 [${topologyId}]:`, error.message);
    throw new Error('拓扑不存在或无权限访问');
  }
}

/**
 * 获取拓扑列表
 * @returns {Promise<Array>} 拓扑列表
 */
export async function listTopologies() {
  try {
    const response = await api.get('/orchestration/topologies');
    return (response.topologies || []).map(topo => ({
      id: topo.id,
      name: topo.name,
      description: topo.description,
      status: topo.status,
      lastExecution: topo.last_execution,
      nodeCount: (topo.nodes || []).length
    }));
  } catch (error) {
    console.error('获取拓扑列表失败:', error.message);
    return [];
  }
}

/**
 * 删除拓扑
 * @param {string} topologyId - 拓扑ID
 * @returns {Promise<void>}
 */
export async function deleteTopology(topologyId) {
  try {
    await api.delete(`/orchestration/topologies/${topologyId}`);
  } catch (error) {
    console.error(`删除拓扑失败 [${topologyId}]:`, error.message);
    throw new Error('拓扑删除失败');
  }
}

export default {
  validateTopology,
  checkResourcePermission,
  executeTopology,
  getExecutionHistory,
  saveTopology,
  getTopology,
  listTopologies,
  deleteTopology
};
