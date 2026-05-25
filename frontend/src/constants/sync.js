// SyncTask 模块常量

export const MODE_OPTIONS = [
  { label: '全量同步', value: 'full' },
  { label: '增量同步', value: 'incremental' },
]

export const FREQUENCY_OPTIONS = [
  { label: '手动', value: 'manual' },
  { label: '每小时', value: 'hourly' },
  { label: '每天', value: 'daily' },
  { label: '每周', value: 'weekly' },
  { label: 'Cron 表达式', value: 'cron' },
]

export const STATUS_MAP = {
  enabled:  { label: '已启用', tagType: 'success' },
  paused:   { label: '已暂停', tagType: 'info' },
  running:  { label: '运行中', tagType: 'warning' },
  failed:   { label: '失败',   tagType: 'danger' },
}

export const STATUS_OPTIONS = Object.entries(STATUS_MAP).map(([value, { label }]) => ({ label, value }))

export const RUN_STATUS_MAP = {
  running: { label: '运行中', tagType: 'warning' },
  success: { label: '成功',   tagType: 'success' },
  failed:  { label: '失败',   tagType: 'danger' },
}

export const DEFAULT_FORM = () => ({
  name: '',
  datasource_id: null,
  mode: '',
  target_table: '',
  primary_key: 'id',
  incremental_field: '',
  frequency: 'manual',
  cron_expression: '',
})
