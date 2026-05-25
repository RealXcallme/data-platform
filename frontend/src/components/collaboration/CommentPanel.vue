<template>
  <div class="cp-root">
    <div class="cp-input" v-if="hasPermission(PERMISSIONS.WORKSPACE_COMMENT)">
      <el-input v-model="newComment" type="textarea" :rows="2" placeholder="输入评论..." />
      <el-button type="primary" size="small" @click="postComment" :loading="posting" style="margin-top:8px">发布</el-button>
    </div>
    <div v-loading="loading">
      <div v-for="c in sortedComments" :key="c.id" class="cp-item" :style="{ marginLeft: c.parent_id ? '24px' : '0' }">
        <div class="cp-meta">
          <span class="cp-author">{{ c.author }}</span>
          <span class="cp-time">{{ fmt(c.created_at) }}</span>
          <el-tag v-if="c.parent_id" size="small" type="info">回复</el-tag>
        </div>
        <div class="cp-content">{{ c.content }}</div>
      </div>
      <el-empty v-if="!comments.length" description="暂无评论" :image-size="60" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'; import { ElMessage } from 'element-plus'
import { workspaceService } from '@/services'; import { PERMISSIONS } from '@/constants/permissions'; import { useAuthStore } from '@/stores/auth'
const props = defineProps({ workspaceId: { type: Number, required: true } })
const auth = useAuthStore(); const { hasPermission } = auth
const comments = ref([]); const loading = ref(false); const posting = ref(false); const newComment = ref('')
const sortedComments = computed(() => [...comments.value].sort((a, b) => new Date(a.created_at) - new Date(b.created_at)))

async function fetch() { loading.value = true; try { const res = await workspaceService.listComments(props.workspaceId); comments.value = res.items || [] } catch { } finally { loading.value = false } }
async function postComment() { if (!newComment.value.trim()) return; posting.value = true; try { await workspaceService.createComment(props.workspaceId, { content: newComment.value.trim(), resource_type: 'task', resource_id: 0 }); ElMessage.success('已发布'); newComment.value = ''; fetch() } catch { } finally { posting.value = false } }
function fmt(iso) { return iso ? new Date(iso).toLocaleDateString('zh-CN') : '-' }
onMounted(() => fetch())
</script>

<style scoped>
.cp-root{display:flex;flex-direction:column;gap:12px}
.cp-input{display:flex;flex-direction:column}
.cp-item{padding:8px 0;border-bottom:1px solid #F3F4F6}
.cp-meta{display:flex;align-items:center;gap:8px;margin-bottom:4px}
.cp-author{font-weight:500;font-size:13px}.cp-time{font-size:11px;color:#9CA3AF}
.cp-content{font-size:13px;color:#374151}
</style>
