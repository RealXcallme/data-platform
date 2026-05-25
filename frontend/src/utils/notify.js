import { ElMessage, ElNotification } from 'element-plus'

export function notifySuccess(message) {
  ElMessage.success(message)
}

export function notifyError(message) {
  ElMessage.error(message)
}

export function notifyWarning(message) {
  ElMessage.warning(message)
}

export function notifyInfo(message) {
  ElMessage.info(message)
}

export function notifyErrorWithTrace(message, traceId) {
  ElNotification({
    title: '操作失败',
    message: `${message}\nTrace ID: ${traceId}`,
    type: 'error',
    duration: 6000,
  })
}
