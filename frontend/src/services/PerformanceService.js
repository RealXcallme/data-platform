import api from '../utils/api';

class PerformanceService {
  static async fetchQueryPlan(queryId) {
    try {
      const token = localStorage.getItem('auth_token') || 'default_token_2024';
      const response = await api.get(`/query-plans/${queryId}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'X-Request-Source': 'frontend_performance_module'
        },
        timeout: 15000
      });
      if (response.status !== 'success') {
        throw new Error(`Query plan API error: ${response.message}`);
      }
      if (!response.plan_data || !response.plan_data.plan_tree) {
        throw new Error('Invalid query plan structure received from server');
      }
      return response.plan_data;
    } catch (error) {
      console.error('[PERF_SERVICE] Fetch failed:', error.message);
      switch (error.code) {
        case 'ECONNABORTED':
          throw new Error('请求超时，请检查网络连接或服务器负载');
        case '401':
          localStorage.removeItem('auth_token');
          window.location.href = '/login';
          break;
        default:
          throw new Error('无法获取查询计划数据，请稍后再试');
      }
    }
  }
  static analyzeQueryPlan(queryPlan) {
    if (!queryPlan || !queryPlan.plan_tree) {
      throw new Error('查询计划数据格式错误');
    }
    const g_bottleneckNodes = [];
    let g_totalCost = 0;
    let g_highMemorySortCount = 0;
    let g_nestedLoopThreshold = 5000;
    function traverseNode(node, parentCost = 0) {
      if (!node) return;
      const nodeCost = node.total_cost || 0;
      g_totalCost += nodeCost;
      // 检查顺序扫描节点
      if (node.node_type === 'Seq Scan' && node.relation_name) {
        g_bottleneckNodes.push({
          type: 'Seq Scan',
          table: node.relation_name,
          cost: nodeCost,
          filter: node.filter || '无过滤条件',
          rows: node.estimated_rows || 0,
          relation_id: node.relation_id
        });
      }
      // 检查高成本嵌套循环
      if (node.node_type === 'Nested Loop' && nodeCost > g_nestedLoopThreshold) {
        g_bottleneckNodes.push({
          type: 'High-cost Nested Loop',
          left_table: node.left_table_name,
          right_table: node.right_table_name,
          cost: nodeCost,
          join_condition: node.join_condition || '未指定',
          risk_level: 'critical'
        });
      }
      // 检查内存排序操作
      if (node.node_type === 'Sort' && node.memory_used > 1048576) {
        g_highMemorySortCount++;
      }
      // 递归处理子节点
      if (node.left_child) traverseNode(node.left_child, nodeCost);
      if (node.right_child) traverseNode(node.right_child, nodeCost);
    }
    traverseNode(queryPlan.plan_tree);
    // 计算瓶颈节点占比
    g_bottleneckNodes.forEach(node => {
      node.cost_percentage = ((node.cost / g_totalCost) * 100).toFixed(2);
    });
    return {
      totalCost: g_totalCost,
      bottleneckNodes: g_bottleneckNodes,
      hasHighMemorySort: g_highMemorySortCount > 2,
      criticalBottleneckCount: g_bottleneckNodes.filter(n => n.risk_level === 'critical').length,
      analysisTimestamp: new Date().toISOString()
    };
  }
  static generateOptimizationSuggestions(analysis) {
    const g_suggestions = [];
    // 序列扫描优化建议
    analysis.bottleneckNodes.forEach(node => {
      if (node.type === 'Seq Scan') {
        g_suggestions.push({
          id: `idx_${node.relation_id}_${Date.now()}`,
          type: 'index',
          title: `建议为表${node.table}创建索引`,
          description: `检测到全表扫描（${node.rows}行），过滤条件: ${node.filter}，预计可减少90%I/O`,
          sql: `CREATE INDEX idx_${node.table}_filter ON ${node.table} (${node.filter.split(' AND ')[0]?.split('=')[0] || 'primary_key'});`,
          priority: 'high'
        });
      }
      if (node.type === 'High-cost Nested Loop' && node.cost > 15000) {
        g_suggestions.push({
          id: `nl_${node.left_table}_${Date.now()}`,
          type: 'join',
          title: `优化嵌套循环连接`,
          description: `嵌套循环成本过高(${node.cost})，建议将JOIN字段添加复合索引并调整查询逻辑`,
          sql: `ALTER TABLE ${node.left_table} ADD INDEX idx_${node.left_table}_join (${node.join_condition.split('=')[0]});\nALTER TABLE ${node.right_table} ADD INDEX idx_${node.right_table}_join (${node.join_condition.split('=')[1]});`,
          priority: 'critical'
        });
      }
    });
    // 内存排序优化
    if (analysis.hasHighMemorySort) {
      g_suggestions.push({
        id: `sort_${Date.now()}`,
        type: 'config',
        title: '调整work_mem参数',
        description: `检测到${analysis.criticalBottleneckCount}个高内存排序操作，建议将work_mem从当前16MB提升至64MB`,
        sql: `ALTER SYSTEM SET work_mem = '64MB';\nSELECT pg_reload_conf();`,
        priority: 'medium'
      });
    }
    // 聚合函数优化
    if (analysis.totalCost > 20000) {
      g_suggestions.push({
        id: `agg_${Date.now()}`,
        type: 'aggregation',
        title: '优化聚合计算',
        description: '总查询成本超过20000，建议在GROUP BY前先过滤数据',
        sql: `SELECT COUNT(*), region FROM (SELECT * FROM sales WHERE date > '2024-01-01') AS filtered GROUP BY region;`,
        priority: 'high'
      });
    }
    // 特定场景优化
    if (analysis.bottleneckNodes.some(n => n.table === 'user_activity')) {
      g_suggestions.push({
        id: `activity_${Date.now()}`,
        type: 'partition',
        title: '建议对user_activity表分区',
        description: '检测到大表user_activity频繁查询，建议按时间分区提升查询效率',
        sql: `CREATE TABLE user_activity_partition PARTITION OF user_activity FOR VALUES FROM ('2024-01-01') TO ('2024-04-01');`,
        priority: 'medium'
      });
    }
    return g_suggestions.sort((a, b) =>
      ['critical', 'high', 'medium'].indexOf(a.priority) -
      ['critical', 'high', 'medium'].indexOf(b.priority)
    );
  }
}

export default PerformanceService;
