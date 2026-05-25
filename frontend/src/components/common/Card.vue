<template>
  <div
    :class="cardClasses"
    @mouseenter="isHovered = true"
    @mouseleave="isHovered = false"
  >
    <div v-if="hasHeader" class="card-header">
      <div class="card-header-content">
        <slot name="header">
          <h3 class="card-title">{{ title }}</h3>
          <p v-if="subtitle" class="card-subtitle">{{ subtitle }}</p>
        </slot>
      </div>
      <div v-if="slots.actions" class="card-header-actions">
        <slot name="actions"></slot>
      </div>
    </div>
    
    <div class="card-body">
      <slot></slot>
    </div>
    
    <div v-if="footer || slots.footer" class="card-footer">
      <slot name="footer">
        <div v-if="footer" class="card-footer-content">{{ footer }}</div>
      </slot>
    </div>
    
    <div v-if="loading" class="card-overlay">
      <div class="card-spinner"></div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, useSlots } from 'vue'

const props = defineProps({
  title: {
    type: String,
    default: ''
  },
  subtitle: {
    type: String,
    default: ''
  },
  footer: {
    type: String,
    default: ''
  },
  loading: {
    type: Boolean,
    default: false
  },
  hoverable: {
    type: Boolean,
    default: true
  },
  shadow: {
    type: String,
    default: 'md',
    validator: (value) => ['none', 'sm', 'md', 'lg'].includes(value)
  },
  padding: {
    type: String,
    default: 'md',
    validator: (value) => ['none', 'sm', 'md', 'lg'].includes(value)
  },
  bordered: {
    type: Boolean,
    default: true
  }
})

const slots = useSlots()
const isHovered = ref(false)

const hasHeader = computed(() => {
  return props.title || props.subtitle || slots.header
})

const cardClasses = computed(() => {
  const shadowClasses = {
    none: '',
    sm: 'ui-card-shadow-sm',
    md: 'ui-card-shadow-md',
    lg: 'ui-card-shadow-lg'
  }
  
  const paddingClasses = {
    none: '',
    sm: 'ui-card-padding-sm',
    md: 'ui-card-padding-md',
    lg: 'ui-card-padding-lg'
  }
  
  return [
    'ui-card',
    shadowClasses[props.shadow],
    paddingClasses[props.padding],
    {
      'ui-card-hoverable': props.hoverable,
      'ui-card-hovered': props.hoverable && isHovered.value,
      'ui-card-bordered': props.bordered,
      'ui-card-loading': props.loading
    }
  ]
})
</script>

<style scoped>
.ui-card {
  background: #FFFFFF;
  border-radius: 12px;
  overflow: hidden;
  transition: all 300ms cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
}

.ui-card-shadow-sm {
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08), 0 1px 2px rgba(0, 0, 0, 0.06);
}

.ui-card-shadow-md {
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
}

.ui-card-shadow-lg {
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
}

.ui-card-borderless {
  border: none;
}

.ui-card-bordered {
  border: 1px solid #E5E7EB;
}

.ui-card-hoverable {
  cursor: default;
}

.ui-card-hoverable:hover {
  transform: translateY(-2px);
}

.ui-card-hovered {
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
}

.ui-card-loading {
  pointer-events: none;
}

.ui-card-padding-none .card-body {
  padding: 0;
}

.ui-card-padding-sm .card-body {
  padding: 12px;
}

.ui-card-padding-md .card-body {
  padding: 20px;
}

.ui-card-padding-lg .card-body {
  padding: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px;
  border-bottom: 1px solid #F3F4F6;
}

.card-header-content {
  flex: 1;
}

.card-header-actions {
  display: flex;
  gap: 8px;
}

.card-title {
  font-size: 18px;
  font-weight: 600;
  color: #1F2937;
  margin: 0 0 4px 0;
}

.card-subtitle {
  font-size: 13px;
  color: #6B7280;
  margin: 0;
}

.card-body {
  padding: 20px;
}

.card-footer {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  padding: 16px 20px;
  border-top: 1px solid #F3F4F6;
  background: #F9FAFB;
}

.card-footer-content {
  font-size: 13px;
  color: #6B7280;
}

.card-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
}

.card-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #F3F4F6;
  border-top-color: #3B82F6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 768px) {
  .card-header {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
  
  .card-header-actions {
    width: 100%;
    flex-wrap: wrap;
  }
  
  .card-body {
    padding: 16px;
  }
}
</style>