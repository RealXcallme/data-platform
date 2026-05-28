import { ref, watch, onUnmounted } from 'vue'

export function useAutoSave(saveFn, sources, options = {}) {
  const { debounceMs = 1000 } = options

  const saveState = ref('idle')     // idle | unsaved | saving | saved | error
  const isDirty = ref(false)

  let saveTimer = null
  let retryTimer = null
  let idleTimer = null

  function clearAllTimers() {
    clearTimeout(saveTimer)
    clearTimeout(retryTimer)
    clearTimeout(idleTimer)
  }

  function scheduleSave() {
    clearTimeout(saveTimer)
    clearTimeout(idleTimer)

    saveTimer = setTimeout(async () => {
      saveState.value = 'saving'
      try {
        await saveFn()
        saveState.value = 'saved'
        isDirty.value = false
        // 3 秒后自动回到 idle
        idleTimer = setTimeout(() => {
          if (saveState.value === 'saved') saveState.value = 'idle'
        }, 3000)
      } catch {
        saveState.value = 'error'
        // 5 秒后自动重试
        retryTimer = setTimeout(() => {
          if (saveState.value === 'error') {
            saveState.value = 'unsaved'
            scheduleSave()
          }
        }, 5000)
      }
    }, debounceMs)
  }

  // 监听 sources 变化 → 标记 dirty → 调度保存
  watch(sources, () => {
    isDirty.value = true
    if (saveState.value === 'idle' || saveState.value === 'saved' || saveState.value === 'error') {
      saveState.value = 'unsaved'
    }
    scheduleSave()
  }, { deep: true })

  // 恢复草稿后调用：标记 clean 避免立即自动保存
  function markClean() {
    isDirty.value = false
    saveState.value = 'unsaved'
  }

  onUnmounted(() => clearAllTimers())

  return { saveState, isDirty, markClean }
}
