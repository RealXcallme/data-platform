<template>
  <div class="fb-page">
    <div class="fb-card">
      <div class="fb-code">403</div>
      <h2 class="fb-title">无权限访问</h2>
      <p class="fb-desc">您没有访问该页面的权限，请联系管理员。</p>
      <el-button type="primary" @click="$router.push('/dashboard')">返回首页</el-button>
    </div>
  </div>
</template>

<style scoped>
.fb-page { display: flex; align-items: center; justify-content: center; min-height: 60vh; }
.fb-card { text-align: center; }
.fb-code { font-size: 80px; font-weight: 700; color: #EF4444; line-height: 1; }
.fb-title { font-size: 22px; font-weight: 600; color: #1F2937; margin: 16px 0 8px; }
.fb-desc { font-size: 14px; color: #6B7280; margin: 0 0 24px; }
</style>
