<template>
  <button
    :class="buttonClasses"
    :disabled="disabled || loading"
    :type="type"
    :aria-disabled="disabled || loading"
    :aria-busy="loading"
    @click="handleClick"
    @mouseenter="isHovered = true"
    @mouseleave="isHovered = false"
    @focus="isFocused = true"
    @blur="isFocused = false"
  >
    <span v-if="loading" class="btn-spinner"></span>
    <slot v-else-if="icon && !loading" name="icon">
      <svg v-if="icon" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path :d="icon" />
      </svg>
    </slot>
    <span class="btn-content">
      <slot>{{ defaultText }}</slot>
    </span>
  </button>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  variant: {
    type: String,
    default: 'primary',
    validator: (value) => ['primary', 'secondary', 'outline', 'danger', 'success', 'ghost', 'warning'].includes(value)
  },
  size: {
    type: String,
    default: 'default',
    validator: (value) => ['sm', 'default', 'lg'].includes(value)
  },
  disabled: {
    type: Boolean,
    default: false
  },
  loading: {
    type: Boolean,
    default: false
  },
  type: {
    type: String,
    default: 'button'
  },
  icon: {
    type: String,
    default: ''
  },
  iconRight: {
    type: Boolean,
    default: false
  },
  block: {
    type: Boolean,
    default: false
  },
  pill: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['click'])

const isHovered = ref(false)
const isFocused = ref(false)

const defaultText = computed(() => {
  const texts = {
    primary: '确认',
    secondary: '取消',
    outline: '查看',
    danger: '删除',
    success: '保存',
    ghost: '操作',
    warning: '警告'
  }
  return texts[props.variant] || '按钮'
})

const buttonClasses = computed(() => {
  return [
    'btn',
    `btn-${props.variant}`,
    `btn-${props.size}`,
    {
      'btn-disabled': props.disabled || props.loading,
      'btn-block': props.block,
      'btn-pill': props.pill,
      'btn-hovered': isHovered.value && !props.disabled && !props.loading,
      'btn-focused': isFocused.value && !props.disabled && !props.loading
    }
  ]
})

const handleClick = () => {
  if (!props.disabled && !props.loading) {
    emit('click')
  }
}
</script>

<style scoped>
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 10px 20px;
  font-size: 14px;
  font-weight: 500;
  border-radius: 8px;
  cursor: pointer;
  transition: all 200ms cubic-bezier(0.4, 0, 0.2, 1);
  border: none;
  outline: none;
  font-family: inherit;
  gap: 8px;
  position: relative;
  overflow: hidden;
  min-width: 80px;
}

.btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s ease;
}

.btn:hover::before {
  left: 100%;
}

.btn-primary {
  background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%);
  color: #FFFFFF;
  box-shadow: 0 4px 14px rgba(59, 130, 246, 0.35);
}

.btn-primary:hover:not(:disabled) {
  background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
  box-shadow: 0 6px 20px rgba(59, 130, 246, 0.45);
  transform: translateY(-1px);
}

.btn-primary:active:not(:disabled) {
  transform: translateY(0);
}

.btn-secondary {
  background: #FFFFFF;
  color: #374151;
  border: 1px solid #E5E7EB;
}

.btn-secondary:hover:not(:disabled) {
  background: #F9FAFB;
  border-color: #D1D5DB;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.btn-outline {
  background: transparent;
  color: #3B82F6;
  border: 1px solid #3B82F6;
}

.btn-outline:hover:not(:disabled) {
  background: #DBEAFE;
}

.btn-danger {
  background: linear-gradient(135deg, #EF4444 0%, #DC2626 100%);
  color: #FFFFFF;
  box-shadow: 0 4px 14px rgba(239, 68, 68, 0.35);
}

.btn-danger:hover:not(:disabled) {
  background: linear-gradient(135deg, #DC2626 0%, #B91C1C 100%);
  box-shadow: 0 6px 20px rgba(239, 68, 68, 0.45);
}

.btn-success {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: #FFFFFF;
  box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35);
}

.btn-success:hover:not(:disabled) {
  background: linear-gradient(135deg, #059669 0%, #047857 100%);
  box-shadow: 0 6px 20px rgba(16, 185, 129, 0.45);
}

.btn-ghost {
  background: transparent;
  color: #6B7280;
}

.btn-ghost:hover:not(:disabled) {
  background: #F3F4F6;
  color: #374151;
}

.btn-warning {
  background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
  color: #FFFFFF;
  box-shadow: 0 4px 14px rgba(245, 158, 11, 0.35);
}

.btn-warning:hover:not(:disabled) {
  background: linear-gradient(135deg, #D97706 0%, #B45309 100%);
  box-shadow: 0 6px 20px rgba(245, 158, 11, 0.45);
}

.btn-sm {
  padding: 6px 14px;
  font-size: 12px;
  min-width: 60px;
}

.btn-lg {
  padding: 14px 28px;
  font-size: 16px;
  min-width: 100px;
}

.btn-block {
  width: 100%;
}

.btn-pill {
  border-radius: 9999px;
}

.btn-disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none !important;
  box-shadow: none !important;
}

.btn-hovered {
  transform: translateY(-1px);
}

.btn-focused {
  outline: 2px solid #3B82F6;
  outline-offset: 2px;
}

.btn-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #FFFFFF;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.btn-content {
  display: flex;
  align-items: center;
  gap: 8px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.btn:active:not(:disabled) {
  transform: scale(0.98);
}
</style>
