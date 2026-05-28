// DataSource 模块常量 —— 统一类型选项、默认端口、状态映射
// 后续新增数据源类型只需在此文件扩展

export const DATASOURCE_TYPES = [
  { label: 'MySQL', value: 'MySQL', defaultPort: 3306 },
  { label: 'PostgreSQL', value: 'PostgreSQL', defaultPort: 5432 },
  { label: 'Oracle', value: 'Oracle', defaultPort: 1521 },
  { label: 'MongoDB', value: 'MongoDB', defaultPort: 27017 },
  { label: 'Redis', value: 'Redis', defaultPort: 6379 },
  { label: 'Kafka', value: 'Kafka', defaultPort: 9092 },
  { label: 'Elasticsearch', value: 'Elasticsearch', defaultPort: 9200 },
  { label: 'SQL Server', value: 'SQL Server', defaultPort: 1433 },
]

export const DEFAULT_PORTS = Object.fromEntries(
  DATASOURCE_TYPES.map(t => [t.value, t.defaultPort])
)

export const TYPE_OPTIONS = DATASOURCE_TYPES.map(({ label, value }) => ({ label, value }))

export const STATUS_MAP = {
  healthy: { label: '健康', tagType: 'success' },
  abnormal: { label: '异常', tagType: 'danger' },
  unknown: { label: '未知', tagType: 'info' },
}

export const STATUS_OPTIONS = Object.entries(STATUS_MAP).map(([value, { label }]) => ({ label, value }))

export const DEFAULT_FORM = () => ({
  name: '', type: '', host: '', port: null,
  database: '', username: '', password: '', description: ''
})
