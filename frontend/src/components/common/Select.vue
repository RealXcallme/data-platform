<template>
  <div class="select-wrapper">
    <label v-if="label" class="select-label">
      {{ label }}
      <span v-if="required" class="select-required">*</span>
    </label>
    
    <div :class="selectTriggerClasses" @click="toggleDropdown">
      <span class="select-value">{{ selectedOption ? selectedOption.label : placeholder }}</span>
      
      <svg 
        class="select-arrow" 
        xmlns="http://www.w3.org/2000/svg" 
        width="16" 
        height="16" 
        viewBox="0 0 24 24" 
        fill="none" 
        stroke="currentColor" 
        stroke-width="2" 
        stroke-linecap="round" 
        stroke-linejoin="round"
      >
        <path d="M6 8l4 4 4-4" />
      </svg>
    </div>
    
    <Transition name="dropdown">
      <div v-if="isOpen" class="select-dropdown">
        <div 
          v-for="(option, index) in options" 
          :key="option.value"
          :class="['select-option', { 'select-option-selected': option.value === modelValue, 'select-option-highlighted': highlightedIndex === index }]"
          @click="selectOption(option)"
          @mouseenter="highlightedIndex = index"
        >
          <svg v-if="option.value === modelValue" xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="20 6 9 17 4 12" />
          </svg>
          <span>{{ option.label }}</span>
        </div>
        
        <div v-if="options.length === 0" class="select-empty">
          {{ emptyText }}
        </div>
      </div>
    </Transition>
    
    <p v-if="hint" class="select-hint">{{ hint }}</p>
    <p v-if="error" class="select-error">{{ error }}</p>
  </div>
</template>

<script setup>
import { computed, ref, watch, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  modelValue: {
    type: [String, Number],
    default: ''
  },
  label: {
    type: String,
    default: ''
  },
  placeholder: {
    type: String,
    default: '请选择'
  },
  options: {
    type: Array,
    default: () => []
  },
  disabled: {
    type: Boolean,
    default: false
  },
  required: {
    type: Boolean,
    default: false
  },
  emptyText: {
    type: String,
    default: '暂无选项'
  },
  hint: {
    type: String,
    default: ''
  },
  error: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue', 'change'])

const isOpen = ref(false)
const highlightedIndex = ref(-1)

const selectedOption = computed(() => {
  return props.options.find(opt => opt.value === props.modelValue)
})

const selectTriggerClasses = computed(() => {
  return [
    'ui-select',
    {
      'ui-select-focused': isOpen.value,
      'ui-select-disabled': props.disabled,
      'ui-select-error': !!props.error,
      'ui-select-selected': !!selectedOption.value
    }
  ]
})

const toggleDropdown = () => {
  if (!props.disabled) {
    isOpen.value = !isOpen.value
    highlightedIndex.value = props.options.findIndex(opt => opt.value === props.modelValue)
  }
}

const selectOption = (option) => {
  emit('update:modelValue', option.value)
  emit('change', option)
  isOpen.value = false
}

const handleClickOutside = (event) => {
  const selectWrapper = event.target.closest('.select-wrapper')
  if (!selectWrapper) {
    isOpen.value = false
  }
}

const handleKeydown = (event) => {
  if (!isOpen.value) {
    if (event.key === 'ArrowDown' || event.key === 'Enter') {
      event.preventDefault()
      isOpen.value = true
      highlightedIndex.value = props.options.findIndex(opt => opt.value === props.modelValue)
      if (highlightedIndex.value === -1) {
        highlightedIndex.value = 0
      }
    }
    return
  }

  switch (event.key) {
    case 'ArrowDown':
      event.preventDefault()
      highlightedIndex.value = Math.min(highlightedIndex.value + 1, props.options.length - 1)
      break
    case 'ArrowUp':
      event.preventDefault()
      highlightedIndex.value = Math.max(highlightedIndex.value - 1, 0)
      break
    case 'Enter':
      event.preventDefault()
      if (highlightedIndex.value >= 0 && highlightedIndex.value < props.options.length) {
        selectOption(props.options[highlightedIndex.value])
      }
      break
    case 'Escape':
      event.preventDefault()
      isOpen.value = false
      break
  }
}

watch(() => props.modelValue, (newVal) => {
  highlightedIndex.value = props.options.findIndex(opt => opt.value === newVal)
})

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  document.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
  document.removeEventListener('keydown', handleKeydown)
})
</script>

<style scoped>
.select-wrapper {
  display: flex;
  flex-direction: column;
  gap: 6px;
  position: relative;
}

.select-label {
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  display: flex;
  align-items: center;
  gap: 4px;
}

.select-required {
  color: #EF4444;
}

.ui-select {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  font-size: 14px;
  border: 2px solid #E5E7EB;
  border-radius: 8px;
  background: #FFFFFF;
  color: #1F2937;
  cursor: pointer;
  transition: all 150ms cubic-bezier(0.4, 0, 0.2, 1);
  min-height: 40px;
}

.select-value {
  color: #9CA3AF;
}

.ui-select-selected .select-value {
  color: #1F2937;
}

.select-arrow {
  color: #6B7280;
  transition: transform 200ms;
}

.ui-select-focused {
  border-color: #3B82F6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.ui-select-focused .select-arrow {
  transform: rotate(180deg);
}

.ui-select-disabled {
  background: #F9FAFB;
  color: #9CA3AF;
  cursor: not-allowed;
  opacity: 0.6;
}

.ui-select-error {
  border-color: #EF4444;
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1);
}

.select-dropdown {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  background: #FFFFFF;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
  max-height: 200px;
  overflow-y: auto;
  z-index: 100;
}

.select-option {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  font-size: 14px;
  color: #374151;
  cursor: pointer;
  transition: background 150ms;
}

.select-option:hover {
  background: #F3F4F6;
}

.select-option-highlighted {
  background: #EFF6FF;
  color: #2563EB;
}

.select-option-selected {
  color: #2563EB;
  font-weight: 500;
}

.select-empty {
  padding: 12px;
  text-align: center;
  color: #9CA3AF;
  font-size: 14px;
}

.select-hint {
  font-size: 12px;
  color: #9CA3AF;
  margin: 0;
}

.select-error {
  font-size: 12px;
  color: #EF4444;
  margin: 0;
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: all 200ms ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

@media (max-width: 576px) {
  .ui-select {
    padding: 10px;
    font-size: 13px;
  }
}
</style>