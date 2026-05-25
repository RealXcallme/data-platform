<template>
  <div class="sharing-manager-container">
    <div class="permission-config-card">
      <div class="config-header">
        <h3 class="card-title">数据集共享权限配置</h3>
        <p class="card-subtitle">配置访问权限级别、有效期及影响范围</p>
      </div>
      <div class="config-section">
        <div class="form-row">
          <label class="form-label">权限级别</label>
          <el-radio-group v-model="g_permission_level" class="permission-group">
            <el-radio :label="'READ_ONLY'">仅查看</el-radio>
            <el-radio :label="'EDITABLE'">可编辑</el-radio>
            <el-radio :label="'MANAGER'">管理员</el-radio>
          </el-radio-group>
        </div>
        <div class="form-row">
          <label class="form-label">有效期</label>
          <div class="date-range">
            <el-date-picker
              v-model="g_validity_start"
              type="date"
              placeholder="开始日期"
              :disabled-date="disablePastDates"
            />
            <span class="date-separator">至</span>
            <el-date-picker
              v-model="g_validity_end"
              type="date"
              placeholder="结束日期"
              :disabled-date="(date) => date < g_validity_start"
            />
          </div>
          <div v-if="g_has_custom_expiry" class="expiry-warning">自定义有效期需人工审核</div>
        </div>
        <div class="form-row">
          <label class="form-label">影响范围</label>
          <div class="scope-tree">
            <el-tree
              ref="orgTreeRef"
              :data="g_department_tree"
              show-checkbox
              node-key="id"
              default-expand-all
              :props="{ label: 'name', children: 'children' }"
              @check="handleDepartmentCheck"
            />
          </div>
          <div class="scope-preview">
            <span>当前影响范围: {{ g_preview_scope_text }}</span>
          </div>
        </div>
      </div>
      <div class="action-buttons">
        <el-button @click="resetConfig">重置配置</el-button>
        <el-button type="primary" @click="saveSharingSettings">应用设置</el-button>
      </div>
    </div>
  </div>
</template>
<script setup>
import { ref, computed, onMounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
// 系统预设的部门树结构（模拟真实组织架构）
const g_department_tree = ref([
  {
    id: 1001,
    name: '集团总部',
    children: [
      { id: 1002, name: '技术研发中心', children: [{ id: 1003, name: '大数据实验室' }] },
      { id: 1004, name: '商业分析部', children: [{ id: 1005, name: '销售数据分析组' }] },
      { id: 1006, name: '财务风控部', children: [{ id: 1007, name: '合规审查组' }] }
    ]
  },
  {
    id: 2001,
    name: '区域分公司',
    children: [
      { id: 2002, name: '华南分公司', children: [{ id: 2003, name: '广州办公室' }] },
      { id: 2004, name: '华东分公司', children: [{ id: 2005, name: '上海研发中心' }] }
    ]
  }
]);
// 权限级别配置
const g_permission_level = ref('READ_ONLY');
const g_validity_start = ref(new Date());
const g_validity_end = ref(new Date(Date.now() + 7 * 24 * 60 * 60 * 1000)); // 默认7天后
const g_has_custom_expiry = ref(false);
const g_selected_departments = ref([]);
const orgTreeRef = ref(null);
// 计算影响范围预览文本
const g_preview_scope_text = computed(() => {
  if (g_selected_departments.value.length === 0) return '全部部门';
  const selectedNames = g_selected_departments.value.map(d => d.name);
  return selectedNames.length > 3 
    ? `${selectedNames.slice(0, 3).join(', ')}, ...(${selectedNames.length}个部门)` 
    : selectedNames.join(', ');
});
// 禁用过去日期的函数
const disablePastDates = (date) => {
  return date < new Date(new Date().setHours(0, 0, 0, 0));
};
// 处理部门树选择
const handleDepartmentCheck = (checkedKeys, checkedNodes) => {
  g_selected_departments.value = checkedNodes;
  // 自动验证部门权限层级关系
  const hasAdminDept = checkedNodes.some(node => node.id === 1001);
  if (g_permission_level.value === 'MANAGER' && !hasAdminDept) {
    ElMessage.warning('管理员权限需包含集团总部才能生效');
  }
};
// 重置配置逻辑
const resetConfig = () => {
  g_permission_level.value = 'READ_ONLY';
  g_validity_start.value = new Date();
  g_validity_end.value = new Date(Date.now() + 7 * 24 * 60 * 60 * 1000);
  g_has_custom_expiry.value = false;
  if (orgTreeRef.value) {
    orgTreeRef.value.setCheckedKeys([]);
  }
  g_selected_departments.value = [];
  ElMessage.info('配置已重置为默认值');
};
// 保存设置逻辑
const saveSharingSettings = () => {
  // 验证有效期逻辑
  if (g_validity_end.value < g_validity_start.value) {
    ElMessageBox.alert('结束时间不能早于开始时间', '有效期校验失败', {
      confirmButtonText: '确定',
      callback: () => g_validity_end.value = new Date(g_validity_start.value.getTime() + 24 * 60 * 60 * 1000)
    });
    return;
  }
  // 检查特殊权限组合
  if (g_permission_level.value === 'MANAGER' && g_selected_departments.value.length === 0) {
    ElMessage.error('管理员权限必须指定具体部门范围');
    return;
  }
  // 模拟API调用
  const payload = {
    permission_level: g_permission_level.value,
    validity_period: {
      start: g_validity_start.value.toISOString(),
      end: g_validity_end.value.toISOString()
    },
    department_ids: g_selected_departments.value.map(d => d.id),
    custom_expiry: g_has_custom_expiry.value
  };
  console.log('提交共享配置:', JSON.stringify(payload, null, 2));
  ElMessage.success('共享设置已成功提交，请等待系统审核');
};
// 初始加载时设置默认选中部门
onMounted(() => {
  const defaultDepts = g_department_tree.value[0].children[0].children;
  g_selected_departments.value = defaultDepts;
  orgTreeRef.value.setCheckedKeys(defaultDepts.map(d => d.id));
});
</script>
<style scoped>
.sharing-manager-container {
  padding: 24px;
  max-width: 800px;
  margin: 0 auto;
}
.permission-config-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  padding: 24px;
}
.config-header {
  margin-bottom: 20px;
  border-bottom: 1px solid #eee;
  padding-bottom: 16px;
}
.card-title {
  font-size: 20px;
  color: #333;
  margin-bottom: 4px;
}
.card-subtitle {
  color: #666;
  font-size: 14px;
}
.config-section {
  margin-bottom: 24px;
}
.form-row {
  display: flex;
  flex-direction: column;
  margin-bottom: 16px;
}
.form-label {
  font-weight: 600;
  margin-bottom: 8px;
  color: #444;
}
.permission-group {
  margin-top: 4px;
}
.date-range {
  display: flex;
  align-items: center;
  gap: 12px;
}
.date-separator {
  width: 24px;
  text-align: center;
}
.expiry-warning {
  color: #e6a23c;
  font-size: 13px;
  margin-top: 8px;
}
.scope-tree {
  margin: 8px 0;
  height: 200px;
  overflow-y: auto;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  padding: 8px;
}
.scope-preview {
  margin-top: 10px;
  padding: 8px 12px;
  background: #f8f9fa;
  border-radius: 4px;
  font-size: 14px;
}
.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}
</style>