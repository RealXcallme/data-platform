<template>
  <div class="input-wrapper">
    <label v-if="label" class="input-label">
      {{ label }}
      <span v-if="required" class="input-required">*</span>
    </label>
    
    <div :class="inputGroupClasses">
      <span v-if="prefix" class="input-prefix">{{ prefix }}</span>
      
      <input
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :readonly="readonly"
        :required="required"
        :maxlength="maxlength"
        :minlength="minlength"
        :pattern="pattern"
        :name="name"
        :id="id"
        @input="handleInput"
        @focus="handleFocus"
        @blur="handleBlur"
        @keyup.enter="handleEnter"
        class="ui-input-field"
      />
      
      <span v-if="suffix" class="input-suffix">{{ suffix }}</span>
      
      <button
        v-if="clearable && modelValue && !disabled && !readonly"
        class="input-clear"
        @click="handleClear"
        aria-label="Clear input"
      >
        <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="18" y1="6" x2="6" y2="18" />
          <line x1="6" y1="6" x2="18" y2="18" />
        </svg>
      </button>
    </div>
    
    <p v-if="help" class="input-help">{{ help }}</p>
    <p v-if="error" class="input-error">{{ error }}</p>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  label: {
    type: String,
    default: ''
  },
  placeholder: {
    type: String,
    default: ''
  },
  type: {
    type: String,
    default: 'text',
    validator: (value) => ['text', 'password', 'email', 'number', 'tel', 'url', 'search'].includes(value)
  },
  disabled: {
    type: Boolean,
    default: false
  },
  readonly: {
    type: Boolean,
    default: false
  },
  required: {
    type: Boolean,
    default: false
  },
  clearable: {
    type: Boolean,
    default: false
  },
  prefix: {
    type: String,
    default: ''
  },
  suffix: {
    type: String,
    default: ''
  },
  maxlength: {
    type: Number,
    default: null
  },
  minlength: {
    type: Number,
    default: null
  },
  pattern: {
    type: String,
    default: ''
  },
  name: {
    type: String,
    default: ''
  },
  id: {
    type: String,
    default: ''
  },
  help: {
    type: String,
    default: ''
  },
  error: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue', 'input', 'focus', 'blur', 'enter'])

const isFocused = ref(false)

const inputGroupClasses = computed(() => {
  return [
    'ui-input',
    {
      'ui-input-focused': isFocused.value,
      'ui-input-disabled': props.disabled,
      'ui-input-error': !!props.error,
      'ui-input-prefix': !!props.prefix,
      'ui-input-suffix': !!props.suffix
    }
  ]
})

const handleInput = (event) => {
  emit('update:modelValue', event.target.value)
  emit('input', event)
}

const handleFocus = (event) => {
  isFocused.value = true
  emit('focus', event)
}

const handleBlur = (event) => {
  isFocused.value = false
  emit('blur', event)
}

const handleClear = () => {
  emit('update:modelValue', '')
}

const handleEnter = (event) => {
  emit('enter', event)
}
</script>

<style scoped>
.input-wrapper {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.input-label {
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  display: flex;
  align-items: center;
  gap: 4px;
}

.input-required {
  color: #EF4444;
}

.ui-input {
  position: relative;
  display: flex;
  align-items: center;
}

.ui-input-field {
  width: 100%;
  padding: 10px 14px;
  font-size: 14px;
  border: 2px solid #E5E7EB;
  border-radius: 8px;
  background: #FFFFFF;
  color: #1F2937;
  transition: all 150ms cubic-bezier(0.4, 0, 0.2, 1);
  outline: none;
  font-family: inherit;
}

.ui-input-field::placeholder {
  color: #9CA3AF;
}

.ui-input-field:focus {
  border-color: #3B82F6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.ui-input-field:disabled,
.ui-input-field[readonly] {
  background: #F9FAFB;
  color: #9CA3AF;
  cursor: not-allowed;
}

.ui-input-focused .ui-input-field {
  border-color: #3B82F6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.ui-input-disabled {
  opacity: 0.6;
  pointer-events: none;
}

.ui-input-error .ui-input-field {
  border-color: #EF4444;
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1);
}

.input-prefix,
.input-suffix {
  display: flex;
  align-items: center;
  padding: 0 12px;
  font-size: 14px;
  color: #6B7280;
  background: #F3F4F6;
  border: 2px solid #E5E7EB;
  border-right: none;
  border-radius: 8px 0 0 8px;
  height: 40px;
}

.input-suffix {
  border-left: none;
  border-right: 2px solid #E5E7EB;
  border-radius: 0 8px 8px 0;
}

.ui-input-focused .input-prefix,
.ui-input-focused .input-suffix {
  border-color: #3B82F6;
}

.ui-input-error .input-prefix,
.ui-input-error .input-suffix {
  border-color: #EF4444;
}

.input-clear {
  position: absolute;
  right: 10px;
  background: #F3F4F6;
  border: none;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #6B7280;
  cursor: pointer;
  transition: all 150ms;
}

.input-clear:hover {
  background: #E5E7EB;
  color: #374151;
}

.input-help {
  font-size: 12px;
  color: #9CA3AF;
  margin: 0;
}

.input-error {
  font-size: 12px;
  color: #EF4444;
  margin: 0;
}

@media (max-width: 576px) {
  .ui-input-field {
    padding: 10px;
    font-size: 13px;
  }
}
</style>