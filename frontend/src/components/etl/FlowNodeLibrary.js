const nodeSchemas = [
  {
    type: 'deduplication',
    name: '去重',
    description: '基于指定字段移除重复记录',
    params: [
      {
        name: 'fields',
        type: 'array',
        required: true,
        description: '参与去重的字段列表',
        validation: (value) => {
          if (!Array.isArray(value)) {
            throw new Error('fields must be an array');
          }
          if (value.length === 0) {
            throw new Error('fields array cannot be empty');
          }
          for (let i = 0; i < value.length; i++) {
            if (typeof value[i] !== 'string') {
              throw new Error(`field at index ${i} is not a string`);
            }
          }
        }
      },
      {
        name: 'keep',
        type: 'string',
        required: true,
        options: ['first', 'last'],
        description: '保留重复记录的第一个或最后一个',
        validation: (value) => {
          if (value !== 'first' && value !== 'last') {
            throw new Error('keep must be either "first" or "last"');
          }
        }
      }
    ]
  },
  {
    type: 'fill_missing',
    name: '缺失值填充',
    description: '使用指定方法填充空值',
    params: [
      {
        name: 'field',
        type: 'string',
        required: true,
        description: '需要填充的字段名',
        validation: (value) => {
          if (typeof value !== 'string' || value.trim() === '') {
            throw new Error('field must be a non-empty string');
          }
        }
      },
      {
        name: 'method',
        type: 'string',
        required: true,
        options: ['mean', 'median', 'mode', 'constant'],
        description: '填充方法',
        validation: (value) => {
          if (!['mean', 'median', 'mode', 'constant'].includes(value)) {
            throw new Error(`method must be one of: mean, median, mode, constant`);
          }
        }
      },
      {
        name: 'value',
        type: 'number',
        required: false,
        description: '当method为constant时的填充值',
        validation: (value, params) => {
          if (params.method === 'constant' && (typeof value !== 'number' || isNaN(value))) {
            throw new Error('value must be a valid number when method is constant');
          }
        }
      }
    ]
  },
  {
    type: 'format_conversion',
    name: '格式转换',
    description: '对字段进行格式转换，如日期格式化、数值转换等',
    params: [
      {
        name: 'field',
        type: 'string',
        required: true,
        description: '需要转换的字段名',
        validation: (value) => {
          if (typeof value !== 'string' || value.trim() === '') {
            throw new Error('field must be a non-empty string');
          }
        }
      },
      {
        name: 'targetType',
        type: 'string',
        required: true,
        options: ['date', 'integer', 'float', 'string'],
        description: '目标数据类型',
        validation: (value) => {
          if (!['date', 'integer', 'float', 'string'].includes(value)) {
            throw new Error('targetType must be one of: date, integer, float, string');
          }
        }
      },
      {
        name: 'dateFormat',
        type: 'string',
        required: false,
        description: '日期格式（仅当targetType为date时有效）',
        validation: (value, params) => {
          if (params.targetType === 'date' && (typeof value !== 'string' || value.trim() === '')) {
            throw new Error('dateFormat is required when targetType is date');
          }
        }
      },
      {
        name: 'decimalPlaces',
        type: 'number',
        required: false,
        description: '小数位数（仅当targetType为float时有效）',
        validation: (value, params) => {
          if (params.targetType === 'float' && (typeof value !== 'number' || value < 0 || !Number.isInteger(value))) {
            throw new Error('decimalPlaces must be a non-negative integer');
          }
        }
      }
    ]
  },
  {
    type: 'field_rename',
    name: '字段重命名',
    description: '将字段名修改为新名称',
    params: [
      {
        name: 'renameMap',
        type: 'object',
        required: true,
        description: '键为旧字段名，值为新字段名的对象',
        validation: (value) => {
          if (typeof value !== 'object' || Array.isArray(value)) {
            throw new Error('renameMap must be an object');
          }
          for (const [oldName, newName] of Object.entries(value)) {
            if (typeof oldName !== 'string' || oldName.trim() === '' || typeof newName !== 'string' || newName.trim() === '') {
              throw new Error('both oldName and newName must be non-empty strings');
            }
          }
        }
      }
    ]
  },
  {
    type: 'regex_extraction',
    name: '正则提取',
    description: '使用正则表达式从字符串字段中提取子串',
    params: [
      {
        name: 'field',
        type: 'string',
        required: true,
        description: '需要处理的字段名',
        validation: (value) => {
          if (typeof value !== 'string' || value.trim() === '') {
            throw new Error('field must be a non-empty string');
          }
        }
      },
      {
        name: 'pattern',
        type: 'string',
        required: true,
        description: '正则表达式模式',
        validation: (value) => {
          if (typeof value !== 'string' || value.trim() === '') {
            throw new Error('pattern must be a non-empty string');
          }
          try {
            new RegExp(value);
          } catch (e) {
            throw new Error('invalid regular expression pattern');
          }
        }
      },
      {
        name: 'groupIndex',
        type: 'number',
        required: true,
        description: '要提取的捕获组索引',
        validation: (value) => {
          if (typeof value !== 'number' || value < 0 || !Number.isInteger(value)) {
            throw new Error('groupIndex must be a non-negative integer');
          }
        }
      }
    ]
  },
  {
    type: 'row_filter',
    name: '行过滤',
    description: '根据条件筛选符合条件的行',
    params: [
      {
        name: 'condition',
        type: 'string',
        required: true,
        description: '过滤条件（例如 "age > 18 AND gender == \'male\'"）',
        validation: (value) => {
          if (typeof value !== 'string' || value.trim() === '') {
            throw new Error('condition must be a non-empty string');
          }
        }
      }
    ]
  },
  {
    type: 'sort_records',
    name: '排序',
    description: '按指定字段对记录进行排序',
    params: [
      {
        name: 'sortField',
        type: 'string',
        required: true,
        description: '排序依据的字段名',
        validation: (value) => {
          if (typeof value !== 'string' || value.trim() === '') {
            throw new Error('sortField must be a non-empty string');
          }
        }
      },
      {
        name: 'order',
        type: 'string',
        required: true,
        options: ['asc', 'desc'],
        description: '排序顺序',
        validation: (value) => {
          if (value !== 'asc' && value !== 'desc') {
            throw new Error('order must be "asc" or "desc"');
          }
        }
      }
    ]
  },
  {
    type: 'aggregate',
    name: '聚合',
    description: '按字段分组并进行聚合计算',
    params: [
      {
        name: 'groupBy',
        type: 'array',
        required: true,
        description: '分组字段列表',
        validation: (value) => {
          if (!Array.isArray(value) || value.length === 0) {
            throw new Error('groupBy must be a non-empty array');
          }
          for (const field of value) {
            if (typeof field !== 'string') {
              throw new Error('all groupBy fields must be strings');
            }
          }
        }
      },
      {
        name: 'aggregations',
        type: 'array',
        required: true,
        description: '聚合操作列表',
        validation: (value) => {
          if (!Array.isArray(value) || value.length === 0) {
            throw new Error('aggregations must be a non-empty array');
          }
          value.forEach(agg => {
            if (typeof agg.field !== 'string' || typeof agg.operation !== 'string' || !['sum', 'avg', 'min', 'max', 'count'].includes(agg.operation)) {
              throw new Error('each aggregation must have valid field and operation');
            }
          });
        }
      }
    ]
  }
];
export function validateNodeParams(nodeType, params) {
  const schema = nodeSchemas.find(schema => schema.type === nodeType);
  if (!schema) {
    throw new Error(`Node type "${nodeType}" not found in library`);
  }
  schema.params.forEach(param => {
    if (param.required && !(param.name in params)) {
      throw new Error(`Required parameter "${param.name}" is missing`);
    }
    if (param.name in params) {
      const value = params[param.name];
      if (param.validation) {
        try {
          param.validation(value, params);
        } catch (e) {
          throw new Error(`Parameter "${param.name}": ${e.message}`);
        }
      }
      if (param.type === 'array' && !Array.isArray(value)) {
        throw new Error(`"${param.name}" must be an array`);
      } else if (param.type === 'object' && typeof value !== 'object') {
        throw new Error(`"${param.name}" must be an object`);
      } else if (param.type === 'string' && typeof value !== 'string') {
        throw new Error(`"${param.name}" must be a string`);
      } else if (param.type === 'number' && typeof value !== 'number') {
        throw new Error(`"${param.name}" must be a number`);
      }
      if (param.options && !param.options.includes(value)) {
        throw new Error(`"${param.name}" must be one of: ${param.options.join(', ')}`);
      }
    }
  });
  const allowedParams = schema.params.map(p => p.name);
  for (const key in params) {
    if (!allowedParams.includes(key)) {
      throw new Error(`Unexpected parameter "${key}" for node type "${nodeType}"`);
    }
  }
  return true;
}
export function getNodes() {
  return nodeSchemas.map(schema => ({
    type: schema.type,
    name: schema.name,
    description: schema.description
  }));
}