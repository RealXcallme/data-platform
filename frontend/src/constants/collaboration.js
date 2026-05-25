// Collaboration 模块常量
export const WORKSPACE_STATUS_OPTIONS = [
  { label: '活跃', value: 'active' },
  { label: '已归档', value: 'archived' },
]

export const MEMBER_ROLE_OPTIONS = [
  { label: '拥有者', value: 'owner' },
  { label: '管理员', value: 'admin' },
  { label: '成员',   value: 'member' },
  { label: '观察者', value: 'viewer' },
]

export const TASK_STATUS_OPTIONS = [
  { label: '待办',    value: 'todo' },
  { label: '进行中',  value: 'doing' },
  { label: '已完成',  value: 'done' },
  { label: '阻塞',    value: 'blocked' },
]

export const TASK_PRIORITY_OPTIONS = [
  { label: '低',   value: 'low' },
  { label: '中',   value: 'medium' },
  { label: '高',   value: 'high' },
]

export const RESOURCE_TYPE_OPTIONS = [
  { label: '看板',    value: 'dashboard' },
  { label: 'ETL流程', value: 'etl_flow' },
  { label: '报表',    value: 'report' },
]

export const DEFAULT_WORKSPACE = () => ({ name: '', description: '' })
