import api from '../utils/api';

const SENSOR_CACHE_BUFFER = new Map();
const DEFAULT_SAMPLE_RATIO = 0.15;
const MIN_SAMPLE_ROWS = 15;
const CACHE_EXPIRY_MS = 450000; // 7.5 minutes

function sampleData(rawData, sampleConfig) {
  if (!rawData || rawData.length === 0) return [];
  const effectiveSize = sampleConfig.isPercentage
    ? Math.max(MIN_SAMPLE_ROWS, Math.floor(rawData.length * sampleConfig.value))
    : Math.min(sampleConfig.value, rawData.length);
  if (effectiveSize >= rawData.length) return [...rawData];
  const shuffled = [...rawData];
  for (let i = shuffled.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
  }
  return shuffled.slice(0, effectiveSize);
}

function inferColumnType(columnValues) {
  const cleanValues = columnValues.filter(v => v != null && v !== '').map(String);
  if (cleanValues.length === 0) return { type: 'string', confidence: 0.8 };
  let numMatches = 0;
  let dateMatches = 0;
  const floatPrecision = [];
  for (const val of cleanValues) {
    const num = parseFloat(val);
    if (!isNaN(num) && isFinite(num)) {
      numMatches++;
      if (num % 1 !== 0) floatPrecision.push(val.split('.')[1]?.length || 0);
    }
    if (/^\d{4}[-\/]\d{1,2}[-\/]\d{1,2}$/.test(val) || /^\d{1,2}[-\/]\d{1,2}[-\/]\d{4}$/.test(val)) {
      dateMatches++;
    }
  }
  const total = cleanValues.length;
  const numRatio = numMatches / total;
  const dateRatio = dateMatches / total;
  const avgPrecision = floatPrecision.length > 0
    ? Math.round(floatPrecision.reduce((a, b) => a + b, 0) / floatPrecision.length)
    : 0;
  if (numRatio > 0.85 && avgPrecision > 0) {
    return { type: 'float', confidence: numRatio, decimalPlaces: avgPrecision };
  } else if (numRatio > 0.9) {
    return { type: 'integer', confidence: numRatio };
  } else if (dateRatio > 0.75) {
    return { type: 'date', confidence: dateRatio };
  }
  return { type: 'string', confidence: 0.85 };
}

class DataPreviewService {
  constructor() {
    this.requestTimeout = 15000;
    this.maxCachedEntries = 50;
  }
  async fetchPreview(datasetId, sampleConfig = { value: DEFAULT_SAMPLE_RATIO, isPercentage: true }) {
    const cacheKey = `preview_${datasetId}_${JSON.stringify(sampleConfig)}`;
    const cached = SENSOR_CACHE_BUFFER.get(cacheKey);
    if (cached && Date.now() - cached.timestamp < CACHE_EXPIRY_MS) {
      return cached.data;
    }
    try {
      const response = await api.get(`/datasets/${datasetId}/preview`, {
        timeout: this.requestTimeout,
        params: {
          sample: sampleConfig.value,
          sample_type: sampleConfig.isPercentage ? 'ratio' : 'absolute',
          min_rows: MIN_SAMPLE_ROWS
        }
      });
      const rawRows = response.rows || [];
      const sampledData = sampleData(rawRows, sampleConfig);
      this._pruneCache();
      SENSOR_CACHE_BUFFER.set(cacheKey, {
        timestamp: Date.now(),
        data: sampledData,
        source: `dataset_${datasetId}`
      });
      return sampledData;
    } catch (error) {
      if (error.code === 'ECONNABORTED') {
        throw new Error('数据预览请求超时，请检查网络连接');
      }
      throw new Error(`预览数据获取失败: ${error.message}`);
    }
  }
  analyzeColumnTypes(data) {
    if (!data || data.length === 0) return {};
    const columns = Object.keys(data[0]);
    const typeAnalysis = {};
    columns.forEach(col => {
      const colValues = data.map(row => row[col]);
      typeAnalysis[col] = inferColumnType(colValues);
    });
    return typeAnalysis;
  }
  _pruneCache() {
    if (SENSOR_CACHE_BUFFER.size <= this.maxCachedEntries) return;
    const sortedKeys = Array.from(SENSOR_CACHE_BUFFER.keys())
      .sort((a, b) => SENSOR_CACHE_BUFFER.get(a).timestamp - SENSOR_CACHE_BUFFER.get(b).timestamp);
    for (let i = 0; i < sortedKeys.length - this.maxCachedEntries; i++) {
      SENSOR_CACHE_BUFFER.delete(sortedKeys[i]);
    }
  }
  invalidateCache(datasetId) {
    const regex = new RegExp(`^preview_${datasetId}_`);
    for (const key of SENSOR_CACHE_BUFFER.keys()) {
      if (regex.test(key)) {
        SENSOR_CACHE_BUFFER.delete(key);
      }
    }
  }
}

export default new DataPreviewService();
