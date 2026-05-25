<template>
  <div class="page-container">
    <div class="page-header">
      <h1>评论与@提及机制</h1>
      <p>与团队成员就数据和报告进行高效沟通</p>
    </div>

    <div class="section-card">
      <div class="card-header">
        <h2>评论</h2>
        <button class="btn btn-primary">申请访问权限</button>
      </div>
      <textarea v-model="newComment" class="comment-input" placeholder="在此输入评论，支持@成员、插入代码片段或上传附件..."></textarea>
      <button class="btn btn-primary submit-btn">提交评论</button>

      <div class="comments-list">
        <div v-for="(comment, index) in comments" :key="index" class="comment-item">
          <div class="comment-header">
            <span class="comment-author">{{ comment.author }}</span>
            <span class="comment-time">{{ comment.time }}</span>
          </div>
          <div class="comment-content">
            <p>{{ comment.content }}</p>
            <div v-if="comment.code" class="code-block">
              <pre>{{ comment.code }}</pre>
            </div>
            <div v-if="comment.attachment" class="attachment">
              <span class="attachment-icon">📄</span>
              <span class="attachment-name">{{ comment.attachment }}</span>
              <a href="#" class="attachment-link">下载</a>
              <a href="#" class="attachment-link">查看详情</a>
            </div>
          </div>
          <div class="comment-actions">
            <a href="#" class="action-link">回复</a>
            <a href="#" class="action-link">编辑</a>
            <a href="#" class="action-link">删除</a>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const newComment = ref('')

const comments = [
  {
    author: '张三',
    time: '2024-01-15 11:05:30',
    content: '@李四, 这个报告的数据似乎有点问题，请帮忙核实一下T001任务的处理日志。',
    code: "SELECT COUNT(*) FROM orders WHERE status = 'failed';",
    attachment: '报告_v2.1.pdf'
  },
  {
    author: '李四',
    time: '2024-01-15 11:10:15',
    content: '@张三, 已收到，正在检查T001日志。附件已下载，分析无误。',
    code: '',
    attachment: '截图.png'
  },
  {
    author: '王五',
    time: '2024-01-15 11:15:40',
    content: '@所有人, 关于本周的数据概览，我上传了一份分析文档。',
    code: '',
    attachment: '数据概览_周报.xlsx'
  }
]
</script>

<style scoped>
.page-container {
  padding: 24px;
  min-height: calc(100vh - 60px);
  background: #f5f7fa;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px 0;
}

.page-header p {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}

.section-card {
  background: white;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-header h2 {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.btn {
  padding: 10px 20px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  border: none;
  transition: all 0.3s;
}

.btn-primary {
  background: #2563eb;
  color: white;
}

.btn-primary:hover {
  background: #1d4ed8;
}

.comment-input {
  width: 100%;
  min-height: 100px;
  padding: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  resize: vertical;
  margin-bottom: 16px;
  box-sizing: border-box;
}

.submit-btn {
  float: right;
}

.comments-list {
  margin-top: 40px;
}

.comment-item {
  padding: 20px 0;
  border-bottom: 1px solid #f3f4f6;
}

.comment-item:last-child {
  border-bottom: none;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.comment-author {
  font-weight: 600;
  color: #1f2937;
}

.comment-time {
  font-size: 13px;
  color: #9ca3af;
}

.comment-content {
  margin-bottom: 12px;
}

.comment-content p {
  margin: 0;
  color: #374151;
  line-height: 1.6;
}

.code-block {
  background: #1f2937;
  border-radius: 6px;
  padding: 12px;
  margin-top: 12px;
  overflow-x: auto;
}

.code-block pre {
  margin: 0;
  color: #e5e7eb;
  font-family: monospace;
  font-size: 13px;
}

.attachment {
  display: flex;
  align-items: center;
  gap: 10px;
  background: #f3f4f6;
  padding: 10px 12px;
  border-radius: 6px;
  margin-top: 12px;
  width: fit-content;
}

.attachment-icon {
  font-size: 20px;
}

.attachment-name {
  color: #374151;
  font-weight: 500;
}

.attachment-link {
  color: #2563eb;
  text-decoration: none;
  font-size: 13px;
  padding-left: 8px;
  border-left: 1px solid #d1d5db;
}

.comment-actions {
  display: flex;
  gap: 16px;
}

.action-link {
  color: #6b7280;
  text-decoration: none;
  font-size: 13px;
}

.action-link:hover {
  color: #2563eb;
}
</style>