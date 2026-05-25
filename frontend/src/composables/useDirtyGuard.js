import { onMounted, onUnmounted } from 'vue'
import { onBeforeRouteLeave } from 'vue-router'
import { ElMessageBox } from 'element-plus'

export function useDirtyGuard(isDirty, options = {}) {
  const { confirmMessage = '有未保存的修改，确定离开吗？' } = options

  function onBeforeUnload(e) {
    if (isDirty.value) {
      e.preventDefault()
      e.returnValue = ''
    }
  }

  onMounted(() => {
    window.addEventListener('beforeunload', onBeforeUnload)
  })

  onUnmounted(() => {
    window.removeEventListener('beforeunload', onBeforeUnload)
  })

  onBeforeRouteLeave((to, from) => {
    if (!isDirty.value) return true
    return ElMessageBox.confirm(confirmMessage, '提示', {
      confirmButtonText: '离开',
      cancelButtonText: '留下',
      type: 'warning',
    }).then(() => true).catch(() => false)
  })
}
