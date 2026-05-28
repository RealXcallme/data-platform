<template>
  <div class="page-container">
    <div class="page-header">
      <h1>系统设置</h1>
      <p>系统配置与参数管理，待接入业务逻辑</p>
    </div>
    <el-card shadow="never" class="section-card">
      <template #header>
        <span class="card-title">系统配置</span>
      </template>
      <el-empty description="系统配置 — 待接入业务逻辑" />
    </el-card>
  </div>
</template>

<style scoped>
.page-container { padding: 16px; min-height: calc(100vh - 56px); background: #f5f7fa; display: block; gap: 0; }
.page-header { margin-bottom: 12px; }
.page-header h1 { font-size: 16px; font-weight: 600; margin: 0 0 4px; color: #1f2937; }
.page-header p { font-size: 12px; color: #6b7280; margin: 0; }
.section-card { margin-bottom: 8px; border: 1px solid #e5e7eb; border-radius: 6px; background: #ffffff; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
.section-card :deep(.el-card__header) { padding: 10px 16px; border-bottom: 1px solid #f3f4f6; }
.section-card :deep(.el-card__body) { padding: 16px; }
.card-title { font-size: 14px; font-weight: 600; color: #1f2937; }
</style>
