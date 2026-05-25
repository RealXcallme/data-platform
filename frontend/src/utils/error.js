/** 统一错误归一化——兼容 axios error / backend response / network error / JS Error */
export function normalizeError(error) {
  // 已是归一化对象
  if (error?.normalized) return error

  const result = {
    message: '未知错误',
    code: 0,
    traceId: null,
    normalized: true,
    raw: error,
  }

  // axios response error (from our response interceptor)
  if (error?.status) {
    result.code = error.status
    result.message = error.message || `请求失败 (${error.status})`
    result.traceId = error.trace_id || null
    return result
  }

  // backend error response (parsed)
  if (error?.code && error?.message) {
    result.code = error.code
    result.message = error.message
    result.traceId = error.trace_id || null
    return result
  }

  // network error (no response)
  if (error?.message?.includes('Network') || error?.message?.includes('network')) {
    result.code = 0
    result.message = '网络异常，请检查连接'
    return result
  }

  // axios cancel
  if (error?.__CANCEL__ || error?.message === 'cancel') {
    result.code = -1
    result.message = 'cancel'
    return result
  }

  // JS Error
  if (error instanceof Error) {
    result.message = error.message || '未知错误'
  }

  return result
}
