<template>
  <div class="ncp-panel">
    <h4 class="ncp-title">节点配置</h4>

    <template v-if="node && schema">
      <div class="ncp-type-badge">
        <span class="ncp-dot" :style="{ background: schema.color }"></span>
        {{ schema.label }}
      </div>

      <template v-for="field in schema.fields" :key="field.key">
        <!-- readonly -->
        <div v-if="field.type === 'readonly'" class="ncp-field">
          <label class="ncp-label">{{ field.label }}</label>
          <p class="ncp-hint">{{ field.hint?.replace('0', String(local[field.key]?.length ?? 0)) }}</p>
        </div>

        <!-- datasource-select -->
        <div v-else-if="field.type === 'datasource-select'" class="ncp-field">
          <label class="ncp-label">{{ field.label }}</label>
          <el-select
            :model-value="local[field.key]"
            placeholder="选择数据源"
            class="w-full"
            filterable
            clearable
            @update:model-value="v => { local[field.key] = v; emitUpdate() }"
          >
            <el-option v-for="ds in dsOptions" :key="ds.id" :label="`${ds.name} (${ds.type})`" :value="ds.id" />
          </el-select>
        </div>

        <!-- text -->
        <div v-else-if="field.type === 'text'" class="ncp-field">
          <label class="ncp-label">{{ field.label }}</label>
          <el-input
            :model-value="local[field.key] || ''"
            :placeholder="field.placeholder"
            @input="v => { local[field.key] = v; emitUpdate() }"
          />
        </div>

        <!-- textarea -->
        <div v-else-if="field.type === 'textarea'" class="ncp-field">
          <label class="ncp-label">{{ field.label }}</label>
          <el-input
            :model-value="local[field.key] || ''"
            type="textarea"
            :rows="3"
            :placeholder="field.placeholder"
            @input="v => { local[field.key] = v; emitUpdate() }"
          />
        </div>

        <!-- select -->
        <div v-else-if="field.type === 'select'" class="ncp-field">
          <label class="ncp-label">{{ field.label }}</label>
          <el-select
            :model-value="local[field.key]"
            class="w-full"
            @update:model-value="v => { local[field.key] = v; emitUpdate() }"
          >
            <el-option v-for="opt in field.options" :key="opt.value" :label="opt.label" :value="opt.value" />
          </el-select>
        </div>
      </template>

      <el-divider />
      <el-button size="small" @click="$emit('delete')">删除节点</el-button>
    </template>

    <el-empty v-else description="选择一个节点" :image-size="60" />
  </div>
</template>

<script setup>
import { ref, reactive, watch, onMounted, computed } from 'vue'
import { dataSourceService } from '@/services'
import { NODE_SCHEMAS } from '@/constants/etl'

const props = defineProps({
  node: { type: Object, default: null }
})
const emit = defineEmits(['update:data', 'delete'])

const dsOptions = ref([])
const local = reactive({})

const schema = computed(() => props.node ? NODE_SCHEMAS[props.node.type] : null)

watch(() => props.node?.data, (d) => {
  if (d) Object.assign(local, { ...d })
}, { immediate: true, deep: true })

function emitUpdate() {
  emit('update:data', { ...local })
}

async function fetchDatasources() {
  try {
    const res = await dataSourceService.list({ page_size: 200 })
    dsOptions.value = res.items || []
  } catch { dsOptions.value = [] }
}

onMounted(() => fetchDatasources())
</script>

<style scoped>
.ncp-panel {
  width: 240px; background: #FFF; border-left: 1px solid #E5E7EB;
  padding: 12px; overflow-y: auto; flex-shrink: 0;
}

.ncp-title {
  font-size: 13px; font-weight: 600; color: #6B7280;
  margin: 0 0 12px 0; text-transform: uppercase; letter-spacing: 0.5px;
}

.ncp-type-badge {
  display: flex; align-items: center; gap: 6px; font-size: 13px;
  font-weight: 500; color: #374151; margin-bottom: 16px;
}

.ncp-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }

.ncp-field { margin-bottom: 14px; }

.ncp-label {
  display: block; font-size: 12px; color: #6B7280; margin-bottom: 4px;
}

.ncp-hint { font-size: 12px; color: #9CA3AF; margin: 4px 0 0 0; }

.w-full { width: 100%; }
</style>
