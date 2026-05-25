// Analytics 模块常量
export const CHART_TYPES = {
  line: { label: '折线图', value: 'line' },
  bar:  { label: '柱状图', value: 'bar' },
  pie:  { label: '饼图',   value: 'pie' },
}

export const CHART_TYPE_OPTIONS = Object.values(CHART_TYPES)

export const STATUS_MAP = {
  draft:    { label: '草稿',   tagType: 'info' },
  active:   { label: '已发布',  tagType: 'success' },
  archived: { label: '已归档',  tagType: '' },
}

export const STATUS_OPTIONS = Object.entries(STATUS_MAP).map(([value, { label }]) => ({ label, value }))

export const DEFAULT_DASHBOARD = () => ({ name: '', description: '' })

export const DEFAULT_WIDGET = () => ({
  title: '',
  chart_type: '',
  data_source_type: 'mock',
  config_json: {},
})
