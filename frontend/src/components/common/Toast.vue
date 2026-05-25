<template>
  <Teleport to="body">
    <div class="toast-container">
      <TransitionGroup name="toast">
        <div 
          v-for="toast in toasts" 
          :key="toast.id"
          :class="['toast-item', `toast-item-${toast.type}`]"
        >
          <svg 
            class="toast-icon" 
            xmlns="http://www.w3.org/2000/svg" 
            width="18" 
            height="18" 
            viewBox="0 0 24 24" 
            fill="none" 
            stroke="currentColor" 
            stroke-width="2" 
            stroke-linecap="round" 
            stroke-linejoin="round"
          >
            <path v-if="toast.type === 'success'" d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
            <polyline v-if="toast.type === 'success'" points="22 4 12 14.01 9 11.01" />
            <circle v-if="toast.type === 'error'" cx="12" cy="12" r="10" />
            <line v-if="toast.type === 'error'" x1="15" y1="9" x2="9" y2="15" />
            <line v-if="toast.type === 'error'" x1="9" y1="9" x2="15" y2="15" />
            <path v-if="toast.type === 'warning'" d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z" />
            <path v-if="toast.type === 'warning'" d="M12 9v4" />
            <path v-if="toast.type === 'warning'" d="M12 17h.01" />
            <circle v-if="toast.type === 'info'" cx="12" cy="12" r="10" />
            <line v-if="toast.type === 'info'" x1="12" y1="16" x2="12" y2="12" />
            <line v-if="toast.type === 'info'" x1="12" y1="8" x2="12.01" y2="8" />
          </svg>
          
          <span class="toast-message">{{ toast.message }}</span>
          
          <button 
            v-if="toast.closable" 
            class="toast-close"
            @click="removeToast(toast.id)"
            aria-label="Close toast"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, onUnmounted } from 'vue'

const toasts = ref([])
let toastId = 0
let timers = {}

const addToast = (options) => {
  const id = ++toastId
  const toast = {
    id,
    message: '',
    type: 'info',
    duration: 3000,
    closable: true,
    ...options
  }
  
  toasts.value.push(toast)
  
  if (toast.duration > 0) {
    timers[id] = setTimeout(() => {
      removeToast(id)
    }, toast.duration)
  }
  
  return id
}

const removeToast = (id) => {
  const index = toasts.value.findIndex(t => t.id === id)
  if (index !== -1) {
    toasts.value.splice(index, 1)
    if (timers[id]) {
      clearTimeout(timers[id])
      delete timers[id]
    }
  }
}

const success = (message, options = {}) => addToast({ message, type: 'success', ...options })
const error = (message, options = {}) => addToast({ message, type: 'error', ...options })
const warning = (message, options = {}) => addToast({ message, type: 'warning', ...options })
const info = (message, options = {}) => addToast({ message, type: 'info', ...options })

defineExpose({
  addToast,
  removeToast,
  success,
  error,
  warning,
  info
})

onUnmounted(() => {
  Object.values(timers).forEach(clearTimeout)
})
</script>

<style scoped>
.toast-container {
  position: fixed;
  top: 88px;
  right: 20px;
  z-index: 2000;
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-width: 400px;
}

.toast-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  border-radius: 10px;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
  min-width: 280px;
  position: relative;
  animation: slideInRight 300ms ease;
}

.toast-item-success {
  background: #ECFDF5;
  color: #065F46;
  border-left: 4px solid #10B981;
}

.toast-item-error {
  background: #FEF2F2;
  color: #991B1B;
  border-left: 4px solid #EF4444;
}

.toast-item-warning {
  background: #FFFBEB;
  color: #92400E;
  border-left: 4px solid #F59E0B;
}

.toast-item-info {
  background: #EFF6FF;
  color: #1E40AF;
  border-left: 4px solid #3B82F6;
}

.toast-icon {
  flex-shrink: 0;
}

.toast-message {
  flex: 1;
  font-size: 14px;
  line-height: 1.5;
}

.toast-close {
  background: transparent;
  border: none;
  color: inherit;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  transition: background 150ms;
  opacity: 0.6;
}

.toast-close:hover {
  background: rgba(0, 0, 0, 0.1);
  opacity: 1;
}

.toast-enter-active,
.toast-leave-active {
  transition: all 300ms ease;
}

.toast-enter-from {
  opacity: 0;
  transform: translateX(100%);
}

.toast-leave-to {
  opacity: 0;
  transform: translateX(100%);
}

.toast-move {
  transition: transform 300ms ease;
}

@keyframes slideInRight {
  from {
    opacity: 0;
    transform: translateX(100%);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

@media (max-width: 576px) {
  .toast-container {
    right: 12px;
    left: 12px;
    max-width: none;
  }
  
  .toast-item {
    min-width: auto;
  }
}
</style>
