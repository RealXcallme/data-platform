import { ElMessageBox } from 'element-plus'

const PREFIX = 'etl_backup_'

function key(flowId) {
  return `${PREFIX}${flowId}`
}

function deepClone(obj) {
  try { return JSON.parse(JSON.stringify(obj)) } catch { return obj }
}

/**
 * 保存本地草稿
 */
export function backupToLocal(flowId, data) {
  const payload = {
    flowId,
    flowName: data.flowName || '',
    selectedNodeId: data.selectedNodeId || null,
    nodes: deepClone(data.nodes || []),
    edges: deepClone(data.edges || []),
    savedAt: Date.now(),
  }
  try {
    localStorage.setItem(key(flowId), JSON.stringify(payload))
  } catch {
    // localStorage 满或不可用，静默失败
  }
}

/**
 * 读取本地草稿
 */
export function readLocalBackup(flowId) {
  try {
    const raw = localStorage.getItem(key(flowId))
    if (!raw) return null
    return JSON.parse(raw)
  } catch {
    return null
  }
}

/**
 * 比对本地草稿与服务端数据
 * 返回 { hasBackup, backup, chooseServer }
 * 如果 hasBackup=true 且 chooseServer=false，说明用户选择了恢复草稿
 */
export async function checkLocalBackup(flowId, serverUpdatedAt) {
  const backup = readLocalBackup(flowId)
  if (!backup) return { hasBackup: false, chooseServer: true }

  const serverTime = serverUpdatedAt ? new Date(serverUpdatedAt).getTime() : 0
  if (backup.savedAt <= serverTime) {
    removeLocalBackup(flowId)
    return { hasBackup: false, chooseServer: true }
  }

  // 本地草稿更新 → 弹窗
  try {
    const backupTime = new Date(backup.savedAt).toLocaleString('zh-CN')
    await ElMessageBox.confirm(
      `发现本地草稿（${backupTime}），比服务端更新。是否恢复草稿？`,
      '草稿恢复',
      {
        confirmButtonText: '恢复草稿',
        cancelButtonText: '忽略',
        type: 'info',
      }
    )
    return { hasBackup: true, chooseServer: false, backup }
  } catch {
    return { hasBackup: true, chooseServer: true }
  }
}

/**
 * 条件清除：仅在服务端确认保存成功后调用
 */
export function clearLocalBackupIfServerNewer(flowId, serverUpdatedAt) {
  const backup = readLocalBackup(flowId)
  if (!backup) return
  const serverTime = serverUpdatedAt ? new Date(serverUpdatedAt).getTime() : 0
  if (backup.savedAt <= serverTime) {
    removeLocalBackup(flowId)
  }
}

export function removeLocalBackup(flowId) {
  try { localStorage.removeItem(key(flowId)) } catch { /* */ }
}
