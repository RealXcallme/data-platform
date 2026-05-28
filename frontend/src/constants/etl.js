// ETL Flow 模块常量
import SourceNode from '@/components/etl/nodes/SourceNode.vue'
import MappingNode from '@/components/etl/nodes/MappingNode.vue'
import FilterNode from '@/components/etl/nodes/FilterNode.vue'
import SinkNode from '@/components/etl/nodes/SinkNode.vue'

export const NODE_SCHEMAS = {
  source: {
    label: '数据源',
    color: '#3B82F6',
    component: SourceNode,
    inputs: 0,
    outputs: 1,
    defaultData: { label: '数据源', datasource_id: null, table_name: '' },
    fields: [
      { key: 'datasource_id', label: '数据源', type: 'datasource-select', required: true },
      { key: 'table_name',    label: '源表名',  type: 'text',              placeholder: '例如：users' },
    ],
  },
  mapping: {
    label: '字段映射',
    color: '#F59E0B',
    component: MappingNode,
    inputs: 1,
    outputs: 1,
    defaultData: { label: '字段映射', mappings: [] },
    fields: [
      { key: 'mappings', label: '映射配置', type: 'readonly', hint: `已配置 ${0} 个映射，编辑暂未开放` },
    ],
  },
  filter: {
    label: '过滤',
    color: '#EF4444',
    component: FilterNode,
    inputs: 1,
    outputs: 1,
    defaultData: { label: '过滤条件', condition: '' },
    fields: [
      { key: 'condition', label: '过滤条件', type: 'textarea', placeholder: "例如：status = 'active'" },
    ],
  },
  sink: {
    label: '输出',
    color: '#22C55E',
    component: SinkNode,
    inputs: 1,
    outputs: 0,
    defaultData: { label: '输出', datasource_id: null, target_table: '', write_mode: 'append' },
    fields: [
      { key: 'datasource_id', label: '数据源',   type: 'datasource-select', required: true },
      { key: 'target_table',  label: '目标表',   type: 'text',              placeholder: '例如：dim_users' },
      { key: 'write_mode',    label: '写入模式',  type: 'select', options: [
        { label: '追加 (append)',       value: 'append' },
        { label: '覆盖 (overwrite)',    value: 'overwrite' },
        { label: '更新插入 (upsert)',   value: 'upsert' },
      ]},
    ],
  },
}

// 兼容旧引用（FlowCanvas nodeTypes map 用）
export const NODE_TYPES = Object.fromEntries(
  Object.entries(NODE_SCHEMAS).map(([k, v]) => [k, { label: v.label, color: v.color, component: v.component, defaultData: { ...v.defaultData } }])
)

// vue-flow nodeTypes prop
export const nodeTypeMap = Object.fromEntries(
  Object.entries(NODE_SCHEMAS).map(([k, v]) => [k, v.component])
)

export const STATUS_MAP = {
  draft:    { label: '草稿',   tagType: 'info' },
  active:   { label: '已发布',  tagType: 'success' },
  archived: { label: '已归档',  tagType: '' },
}

export const STATUS_OPTIONS = Object.entries(STATUS_MAP).map(([value, { label }]) => ({ label, value }))

export const RUN_STATUS_STYLES = {
  pending:  { label: '等待中', color: '#9CA3AF', bg: '#F9FAFB' },
  running:  { label: '运行中', color: '#3B82F6', bg: '#EFF6FF' },
  success:  { label: '成功',   color: '#22C55E', bg: '#F0FDF4' },
  failed:   { label: '失败',   color: '#EF4444', bg: '#FEF2F2' },
  skipped:  { label: '已跳过',  color: '#F59E0B', bg: '#FFFBEB' },
}

export const DEFAULT_FORM = () => ({ name: '', description: '' })

// 连线规则
export const EDGE_RULES = {
  canBeSource: ['source', 'mapping', 'filter'],
  canBeTarget: ['mapping', 'filter', 'sink'],
  maxInputs: { sink: 1 },
}

export function validateConnection(sourceNode, targetNode, existingEdges) {
  if (!EDGE_RULES.canBeSource.includes(sourceNode?.type)) {
    return { valid: false, message: `${NODE_SCHEMAS[sourceNode?.type]?.label || sourceNode?.type} 不能作为连线起点` }
  }
  if (!EDGE_RULES.canBeTarget.includes(targetNode?.type)) {
    return { valid: false, message: `${NODE_SCHEMAS[targetNode?.type]?.label || targetNode?.type} 不能作为连线终点` }
  }
  if (sourceNode.id === targetNode.id) {
    return { valid: false, message: '不允许自身连接' }
  }
  // source 不能直接连 sink，至少经过一个 transform 节点
  if (sourceNode.type === 'source' && targetNode.type === 'sink') {
    return { valid: false, message: 'Source 不能直接连接 Sink，中间至少需要一个 Mapping 或 Filter 节点' }
  }
  // 不允许重复 edge
  const duplicate = existingEdges.some(e => e.source === sourceNode.id && e.target === targetNode.id)
  if (duplicate) {
    return { valid: false, message: '连线已存在，不能重复创建' }
  }
  const maxIn = EDGE_RULES.maxInputs[targetNode.type]
  if (maxIn !== undefined) {
    const current = existingEdges.filter(e => e.target === targetNode.id).length
    if (current >= maxIn) {
      return { valid: false, message: `${NODE_SCHEMAS[targetNode.type]?.label} 最多允许 ${maxIn} 个输入连线` }
    }
  }
  return { valid: true }
}
