<template>
  <el-container :class="themeMode" class="responsive-layout">
    <el-header>
      <div v-if="isMobile" class="mobile-menu-toggle" @click="toggleMobileMenu">
        <el-icon><Menu /></el-icon>
      </div>
      <div class="title">大数据协同管理平台</div>
      <div class="theme-toggle" @click="toggleTheme">
        <el-icon>
          <component :is="themeMode === 'light' ? 'Sun' : 'Moon'"></component>
        </el-icon>
      </div>
    </el-header>
    <el-container>
      <el-aside :style="{ width: isMobile ? (mobileMenuVisible ? '250px' : '0') : '250px' }">
        <el-menu :router="true">
          <el-menu-item index="/dashboard">仪表盘</el-menu-item>
          <el-menu-item index="/data-source">数据接入</el-menu-item>
          <el-menu-item index="/etl">ETL清洗</el-menu-item>
          <el-menu-item index="/scheduler">任务调度</el-menu-item>
          <el-menu-item index="/visualization">可视化看板</el-menu-item>
          <el-menu-item index="/permissions">权限管控</el-menu-item>
          <el-menu-item index="/collaboration">团队协作</el-menu-item>
        </el-menu>
      </el-aside>
      <el-main>
        <slot></slot>
      </el-main>
    </el-container>
  </el-container>
</template>
<script>
import { ref, onMounted, onBeforeUnmount } from 'vue';
import { Menu, Sun, Moon } from '@element-plus/icons-vue';
export default {
  components: { Menu, Sun, Moon },
  setup() {
    const isMobile = ref(false);
    const mobileMenuVisible = ref(false);
    const themeMode = ref(localStorage.getItem('theme') || 'light');
    function updateScreenSize() {
      const screenWidth = window.innerWidth;
      isMobile.value = screenWidth < 768;
      if (isMobile.value && mobileMenuVisible.value) {
        mobileMenuVisible.value = false;
      }
    }
    function toggleMobileMenu() {
      mobileMenuVisible.value = !mobileMenuVisible.value;
    }
    function toggleTheme() {
      themeMode.value = themeMode.value === 'light' ? 'dark' : 'light';
      localStorage.setItem('theme', themeMode.value);
      document.documentElement.setAttribute('data-theme', themeMode.value);
    }
    onMounted(() => {
      updateScreenSize();
      window.addEventListener('resize', updateScreenSize);
    });
    onBeforeUnmount(() => {
      window.removeEventListener('resize', updateScreenSize);
    });
    return { isMobile, mobileMenuVisible, themeMode, toggleMobileMenu, toggleTheme };
  }
};
</script>
<style scoped>
.responsive-layout {
  height: 100vh;
  display: flex;
  flex-direction: column;
}
.light-theme {
  background-color: #ffffff;
  color: #000000;
}
.dark-theme {
  background-color: #1a1a1a;
  color: #e0e0e0;
}
.el-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  height: 60px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}
.mobile-menu-toggle {
  cursor: pointer;
  font-size: 1.5rem;
  color: #333;
}
.title {
  font-size: 1.5rem;
  font-weight: bold;
  color: #4a4a4a;
}
.theme-toggle {
  cursor: pointer;
  margin-left: 10px;
  font-size: 1.2rem;
  color: #666;
}
.el-aside {
  transition: width 0.3s ease, background-color 0.3s ease;
  overflow: hidden;
  background-color: #f5f7fa;
}
.dark-theme .el-aside {
  background-color: #2c3137;
}
.el-main {
  padding: 20px;
  overflow-y: auto;
  background-color: #f9fafc;
}
.dark-theme .el-main {
  background-color: #232323;
}
@media (max-width: 767px) {
  .el-aside {
    position: fixed;
    top: 60px;
    left: 0;
    z-index: 1000;
    height: calc(100vh - 60px);
  }
}
</style>