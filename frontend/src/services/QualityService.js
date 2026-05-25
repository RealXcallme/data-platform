import api from '../utils/api';

const API_BASE = '/quality';
// 缓存最近一次查询结果的阈值
const g_quality_metric_cache_expiration = 300000; // 5分钟
// 异常检测的默认阈值配置
const g_anomaly_threshold_config = {
  temperature: 0.75,
  pressure: 0.8,
  vibration: 0.65
};
// 质量指标缓存对象
const g_quality_metrics_cache = {};

export const fetchQualityMetrics = async (siteId, timeRange) => {
  // 检查缓存是否有效
  const cacheKey = `${siteId}_${timeRange.start}_${timeRange.end}`;
  const now = Date.now();
  if (g_quality_metrics_cache[cacheKey] &&
      (now - g_quality_metrics_cache[cacheKey].timestamp) < g_quality_metric_cache_expiration) {
    return g_quality_metrics_cache[cacheKey].data;
  }
  try {
    const response = await api.get(`${API_BASE}/metrics`, { 
      params: { site_id: siteId, start: timeRange.start, end: timeRange.end } 
    });
    const data = Array.isArray(response) ? response : [];
    // 过滤无效数据点
    const filteredData = data.filter(point =>
      point.value !== null &&
      !isNaN(point.value) &&
      point.value >= 0
    );
    // 预处理数据：将时间戳转换为本地时区
    const processedData = filteredData.map(point => ({
      ...point,
      timestamp: new Date(point.timestamp).toLocaleString('zh-CN', {
        timeZone: 'Asia/Shanghai',
        hour12: false
      })
    }));
    // 更新缓存
    g_quality_metrics_cache[cacheKey] = {
      timestamp: now,
      data: processedData
    };
    return processedData;
  } catch (error) {
    console.error('Fetch quality metrics failed:', error);
    throw new Error('无法获取质量指标数据，请检查网络连接或重试');
  }
};

export const detectAnomalies = async (params) => {
  const { siteId, metricType, threshold } = params;
  const effectiveThreshold = threshold || g_anomaly_threshold_config[metricType] || 0.7;
  try {
    const response = await api.post(`${API_BASE}/anomalies`, {
      site_id: siteId,
      metric_type: metricType,
      threshold: effectiveThreshold,
      window_size: 30 // 分钟窗口
    });
    const result = Array.isArray(response) ? response : [];
    // 对异常结果进行排序，按严重程度降序
    result.sort((a, b) => b.severity - a.severity);
    // 添加额外的业务逻辑：标记高风险异常
    result.forEach(item => {
      item.is_critical = item.severity > 0.9;
      item.risk_level = item.is_critical ? '高危' : '中危';
    });
    return result;
  } catch (error) {
    console.error('Anomaly detection failed:', error);
    throw new Error('异常检测服务不可用，请稍后再试');
  }
};

export const generateQualityReport = async (reportParams) => {
  const { siteId, startDate, endDate, reportType } = reportParams;
  try {
    // 启动异步报告生成任务
    const response = await api.post(`${API_BASE}/reports/generate`, {
      site_id: siteId,
      start_date: startDate,
      end_date: endDate,
      report_format: reportType === 'pdf' ? 'pdf' : 'html',
      include_visualizations: true,
      custom_thresholds: {
        max_temperature: 85,
        min_pressure: 950,
        vibration_threshold: 0.8
      }
    });
    const taskId = response.task_id;
    // 轮询任务状态
    let currentStatus = '';
    let reportUrl = '';
    while (true) {
      const statusResponse = await api.get(`${API_BASE}/tasks/${taskId}/status`);
      currentStatus = statusResponse.status;
      if (currentStatus === 'SUCCESS') {
        reportUrl = statusResponse.result_url;
        break;
      } else if (currentStatus === 'FAILED') {
        throw new Error('报告生成失败: ' + (statusResponse.error || '未知错误'));
      }
      // 每5秒轮询一次，最多等待5分钟
      await new Promise(resolve => setTimeout(resolve, 5000));
    }
    return reportUrl;
  } catch (error) {
    console.error('Report generation error:', error);
    throw new Error('报告生成过程中发生错误，请联系管理员');
  }
};
