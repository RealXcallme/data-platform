// 统一格式化工具
// 当前已有 src/utils/index.js（debounce/throttle 等），此文件作为补充

/**
 * 统一日期时间格式化
 * @param {string|null} iso ISO 8601 时间字符串
 * @param {'full'|'short'} mode 'full' 含秒，'short' 不含秒（默认）
 * @returns {string}
 */
export function formatDateTime(iso, mode = 'short') {
  if (!iso) return '-'
  try {
    const options = {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      ...(mode === 'full' ? { second: '2-digit' } : {})
    }
    return new Date(iso).toLocaleString('zh-CN', options)
  } catch {
    return iso
  }
}
