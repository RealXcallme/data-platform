// Execution Monitor 模块常量

export const RUN_STATUS_MAP = {
  running: { label: '运行中', tagType: 'warning' },
  success: { label: '成功',   tagType: 'success' },
  failed:  { label: '失败',   tagType: 'danger' },
}

export const RUN_STATUS_OPTIONS = Object.entries(RUN_STATUS_MAP).map(([value, { label }]) => ({ label, value }))
