<template>
  <div class="fde-page">
    <el-empty :image-size="120">
      <template #description>
        <div class="fde-title">流程设计器</div>
        <div class="fde-desc">请先选择一个 ETL 流程进行设计</div>
      </template>
      <el-button type="primary" :icon="ArrowRight" @click="goList">前往 ETL 流程列表</el-button>
    </el-empty>

    <div class="fde-tips">
      <h3>如何开始？</h3>
      <ol>
        <li>点击下方按钮进入「ETL 流程」列表</li>
        <li>新建或选择一条已有流程</li>
        <li>点击「设计」按钮进入可视化设计器</li>
      </ol>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { ArrowRight } from '@element-plus/icons-vue'

const router = useRouter()
function goList() { router.push('/etl-flows') }
</script>

<style scoped>
.fde-page {
  max-width: 720px;
  margin: 48px auto;
  padding: 32px;
  background: #FFF;
  border: 1px solid #E5E7EB;
  border-radius: 8px;
}
.fde-title { font-size: 18px; font-weight: 600; color: #1F2937; margin-bottom: 4px; }
.fde-desc  { font-size: 14px; color: #6B7280; margin-bottom: 16px; }
.fde-tips  { margin-top: 32px; padding-top: 24px; border-top: 1px solid #E5E7EB; color: #4B5563; }
.fde-tips h3 { font-size: 14px; font-weight: 600; margin-bottom: 8px; color: #1F2937; }
.fde-tips ol { padding-left: 20px; line-height: 2; font-size: 13px; }
</style>
