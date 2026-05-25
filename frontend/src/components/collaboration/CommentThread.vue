<template>
  <div class="comment-thread-container">
    <div class="comment-input-section">
      <el-input
        v-model="g_comment_input"
        type="textarea"
        placeholder="请输入评论内容..."
        :rows="4"
        @input="handleInput"
        class="comment-input"
      />
      <div class="action-buttons">
        <el-button @click="openCodeModal">插入代码</el-button>
        <el-button @click="$refs.fileInput.click()">上传附件</el-button>
        <input
          ref="fileInput"
          type="file"
          multiple
          style="display:none"
          @change="handleFileChange"
        />
        <el-button type="primary" @click="submitComment">提交</el-button>
      </div>
      <div v-if="g_mention_suggestions.length > 0" class="mention-suggestions">
        <div
          v-for="(user, index) in g_mention_suggestions"
          :key="index"
          class="mention-item"
          @click="insertMention(user)"
        >
          {{ user.username }} ({{ user.department }})
        </div>
      </div>
      <div v-if="g_attachments.length > 0" class="attachment-list">
        <div v-for="(file, idx) in g_attachments" :key="idx" class="attachment-item">
          {{ file.name }}
          <el-icon class="attachment-remove" @click="removeAttachment(idx)">
            <Close />
          </el-icon>
        </div>
      </div>
    </div>
    <div class="comments-section">
      <el-card
        v-for="comment in sortedComments"
        :key="comment.id"
        class="comment-card"
      >
        <div class="comment-header">
          <span class="comment-author">{{ comment.creator.name }}</span>
          <span class="comment-time">{{ formatDate(comment.created_at) }}</span>
          <el-button
            v-if="g_editing_comment?.id !== comment.id && canEditComment(comment)"
            size="small"
            @click="startEditing(comment)"
          >编辑</el-button>
          <el-button
            v-if="g_editing_comment?.id !== comment.id && canDeleteComment(comment)"
            size="small"
            type="danger"
            @click="deleteComment(comment.id)"
          >删除</el-button>
        </div>
        <div v-if="g_editing_comment?.id === comment.id" class="editing-comment">
          <el-input v-model="g_comment_input" type="textarea" :rows="3" />
          <div style="margin-top: 10px;">
            <el-button @click="cancelEdit">取消</el-button>
            <el-button type="primary" @click="saveEditedComment">保存</el-button>
          </div>
        </div>
        <div v-else class="comment-content" v-html="renderCommentContent(comment.content)"></div>
      </el-card>
    </div>
    <el-dialog
      v-model="g_code_modal_visible"
      title="插入代码片段"
      width="600px"
    >
      <el-input
        v-model="g_code_content"
        type="textarea"
        :rows="10"
        placeholder="输入代码内容..."
      />
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="g_code_modal_visible = false">取消</el-button>
          <el-button type="primary" @click="submitCodeSnippet">确认</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>
<script setup>
import { ref, computed, onMounted } from 'vue';
import axios from 'axios';
import { ElMessage, ElNotification, Close } from 'element-plus';
const g_comment_input = ref('');
const g_mention_suggestions = ref([]);
const g_is_mention_menu_visible = ref(false);
const g_current_user = ref(null);
const g_comments = ref([]);
const g_attachments = ref([]);
const g_code_modal_visible = ref(false);
const g_code_content = ref('');
const g_permission_level = ref('viewer');
const g_editing_comment = ref(null);
const g_file_size_limit = 10 * 1024 * 1024; // 10MB
const props = defineProps({
  threadId: {
    type: [String, Number],
    required: true
  },
  projectId: {
    type: [String, Number],
    required: true
  }
});
onMounted(async () => {
  try {
    const userRes = await axios.get('/api/current-user');
    g_current_user.value = userRes.data;
    const permRes = await axios.get(`/api/projects/${props.projectId}/permissions`);
    g_permission_level.value = permRes.data.permissionLevel;
  } catch (err) {
    ElMessage.error('初始化失败，请刷新页面');
  }
  loadComments();
});
const loadComments = async () => {
  try {
    const res = await axios.get(`/api/comments/thread/${props.threadId}`);
    g_comments.value = res.data.map(comment => ({
      ...comment,
      created_at: new Date(comment.created_at),
      creator: { id: comment.creator_id, name: comment.creator_name }
    }));
  } catch (err) {
    ElMessage.error('加载评论失败');
  }
};
const submitComment = async () => {
  if (!g_comment_input.value.trim()) return;
  try {
    const formData = new FormData();
    formData.append('content', g_comment_input.value);
    formData.append('thread_id', props.threadId);
    g_attachments.value.forEach(file => formData.append('files', file));
    const res = await axios.post('/api/comments', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    g_comments.value.unshift(res.data);
    g_comment_input.value = '';
    g_attachments.value = [];
    ElMessage.success('评论发布成功');
  } catch (err) {
    ElMessage.error('评论提交失败');
  }
};
const handleInput = (e) => {
  const value = e.target.value;
  const lastAtPos = value.lastIndexOf('@');
  if (lastAtPos !== -1 && value.length - lastAtPos > 1) {
    const keyword = value.substring(lastAtPos + 1).trim();
    if (keyword.length > 0) {
      searchUsers(keyword);
    } else {
      g_is_mention_menu_visible.value = false;
    }
  } else {
    g_is_mention_menu_visible.value = false;
  }
};
const searchUsers = async (keyword) => {
  try {
    const res = await axios.get(`/api/users?query=${keyword}&project_id=${props.projectId}`);
    g_mention_suggestions.value = res.data.slice(0, 5);
    g_is_mention_menu_visible.value = true;
  } catch (err) {
    ElMessage.error('用户搜索失败');
  }
};
const insertMention = (user) => {
  const currentVal = g_comment_input.value;
  const lastAtPos = currentVal.lastIndexOf('@');
  if (lastAtPos === -1) return;
  const prefix = currentVal.substring(0, lastAtPos);
  const suffix = currentVal.substring(lastAtPos + 1);
  const newText = `${prefix}@${user.username} ${suffix}`;
  g_comment_input.value = newText;
  const inputEl = document.querySelector('.comment-input textarea');
  if (inputEl) {
    inputEl.focus();
    inputEl.setSelectionRange(lastAtPos + user.username.length + 2, lastAtPos + user.username.length + 2);
  }
};
const openCodeModal = () => {
  g_code_modal_visible.value = true;
};
const submitCodeSnippet = () => {
  if (!g_code_content.value.trim()) return;
  const codeBlock = `\n\`\`\`javascript\n${g_code_content.value}\n\`\`\`\n`;
  g_comment_input.value += codeBlock;
  g_code_modal_visible.value = false;
  g_code_content.value = '';
};
const handleFileChange = (event) => {
  const files = Array.from(event.target.files);
  for (const file of files) {
    if (file.size > g_file_size_limit) {
      ElMessage.warning(`${file.name} 文件大小超过10MB限制`);
      continue;
    }
    g_attachments.value.push(file);
  }
};
const removeAttachment = (index) => {
  g_attachments.value.splice(index, 1);
};
const canEditComment = (comment) => {
  return g_permission_level.value === 'admin' || 
         g_current_user.value.id === comment.creator.id;
};
const canDeleteComment = (comment) => {
  return g_permission_level.value === 'admin' || 
         g_current_user.value.id === comment.creator.id;
};
const startEditing = (comment) => {
  if (!canEditComment(comment)) {
    ElNotification({ title: '权限不足', message: '您无权编辑此评论', type: 'warning' });
    return;
  }
  g_editing_comment.value = comment;
  g_comment_input.value = comment.content;
};
const cancelEdit = () => {
  g_editing_comment.value = null;
  g_comment_input.value = '';
};
const saveEditedComment = async () => {
  if (!g_editing_comment.value) return;
  try {
    const res = await axios.put(`/api/comments/${g_editing_comment.value.id}`, {
      content: g_comment_input.value
    });
    const index = g_comments.value.findIndex(c => c.id === g_editing_comment.value.id);
    if (index !== -1) {
      g_comments.value[index] = res.data;
    }
    g_editing_comment.value = null;
    ElMessage.success('评论已更新');
  } catch (err) {
    ElMessage.error('更新失败');
  }
};
const deleteComment = async (commentId) => {
  if (!canDeleteComment(g_comments.value.find(c => c.id === commentId))) {
    ElNotification({ title: '权限不足', message: '您无权删除此评论', type: 'warning' });
    return;
  }
  try {
    await axios.delete(`/api/comments/${commentId}`);
    g_comments.value = g_comments.value.filter(c => c.id !== commentId);
    ElMessage.success('评论已删除');
  } catch (err) {
    ElMessage.error('删除失败');
  }
};
const renderCommentContent = (content) => {
  let html = content.replace(/@(\w+)/g, (match, username) => {
    return `<a class="mention-link" href="/users/${username}">@${username}</a>`;
  });
  html = html.replace(/