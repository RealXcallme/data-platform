<template>
  <div class="wd-page">
    <div class="wd-toolbar">
      <el-button @click="$router.push('/workspaces')" :icon="ArrowLeft">返回</el-button>
      <span class="wd-title">{{ ws?.name }}</span>
      <el-tag :type="ws?.status==='active'?'success':''" size="small">{{ ws?.status==='active'?'活跃':'归档' }}</el-tag>
    </div>
    <p class="wd-desc" v-if="ws?.description">{{ ws.description }}</p>

    <div v-loading="loading" v-if="loading" style="min-height:200px" />

    <el-tabs v-else v-model="activeTab" class="wd-tabs">
      <el-tab-pane label="成员" name="members">
        <MemberPanel v-if="ws" :workspace-id="ws.id" />
      </el-tab-pane>
      <el-tab-pane label="公告" name="announcements">
        <AnnouncementPanel v-if="ws" :workspace-id="ws.id" />
      </el-tab-pane>
      <el-tab-pane label="评论" name="comments">
        <CommentPanel v-if="ws" :workspace-id="ws.id" />
      </el-tab-pane>
      <el-tab-pane label="任务" name="tasks">
        <TaskPanel v-if="ws" :workspace-id="ws.id" />
      </el-tab-pane>
      <el-tab-pane label="共享资源" name="resources">
        <ResourcePanel v-if="ws" :workspace-id="ws.id" />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'; import { useRoute } from 'vue-router'; import { ArrowLeft } from '@element-plus/icons-vue'
import { workspaceService } from '@/services'
import MemberPanel from '@/components/collaboration/MemberPanel.vue'
import AnnouncementPanel from '@/components/collaboration/AnnouncementPanel.vue'
import CommentPanel from '@/components/collaboration/CommentPanel.vue'
import TaskPanel from '@/components/collaboration/TaskPanel.vue'
import ResourcePanel from '@/components/collaboration/ResourcePanel.vue'

const route = useRoute(); const ws = ref(null); const loading = ref(false); const activeTab = ref('members')
async function fetchDetail() { loading.value = true; try { ws.value = await workspaceService.get(parseInt(route.params.id)) } catch {} finally { loading.value = false } }
onMounted(() => fetchDetail())
</script>
<style scoped>
.wd-page{display:flex;flex-direction:column;gap:12px}
.wd-toolbar{display:flex;align-items:center;gap:12px;padding:10px 16px;background:#FFF;border-bottom:1px solid #E5E7EB}
.wd-title{font-weight:600;font-size:15px;color:#1F2937;flex:1}
.wd-desc{font-size:13px;color:#6B7280;padding:0 16px;margin:0}
.wd-tabs{padding:0 16px}
</style>
