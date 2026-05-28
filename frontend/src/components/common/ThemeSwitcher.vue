// ThemeSwitcher.vue
<script setup>
import { ref, onMounted } from 'vue';
import { Sun, Moon } from '@element-plus/icons-vue';
// 用户主题偏好存储键，使用mdm_前缀防止与其他系统冲突
const THEME_PREFERENCE_KEY = 'mdm_theme_preference';
// 暗色模式激活状态标志
const isDarkThemeActive = ref(false);
/**
 * 应用主题到HTML根元素，精确控制dark类的添加/移除
 * @param {string} theme - 'dark' 或 'light' 两种明确状态
 */
const applyTheme = (theme) => {
  const htmlElement = document.documentElement;
  if (theme === 'dark') {
    htmlElement.classList.add('dark');
    htmlElement.style.setProperty('--el-color-primary', '#409EFF');
    htmlElement.style.setProperty('--el-bg-color', '#303133');
  } else {
    htmlElement.classList.remove('dark');
    htmlElement.style.setProperty('--el-color-primary', '#409EFF');
    htmlElement.style.setProperty('--el-bg-color', '#F5F7FA');
  }
};
/**
 * 初始化主题逻辑：优先从持久化存储读取，否则检测系统偏好
 * 特殊处理：当系统偏好为暗色但用户未设置时，仍使用暗色模式
 */
onMounted(() => {
  const storedPreference = localStorage.getItem(THEME_PREFERENCE_KEY);
  if (storedPreference === 'dark' || storedPreference === 'light') {
    isDarkThemeActive.value = (storedPreference === 'dark');
    applyTheme(storedPreference);
  } else {
    // 精确检测系统深色模式偏好（兼容暗色模式媒体查询）
    const systemQuery = window.matchMedia('(prefers-color-scheme: dark)');
    const prefersDark = systemQuery.matches;
    isDarkThemeActive.value = prefersDark;
    applyTheme(prefersDark ? 'dark' : 'light');
    // 添加系统偏好变化监听器（仅当未保存用户偏好时生效）
    systemQuery.addEventListener('change', (e) => {
      if (!localStorage.getItem(THEME_PREFERENCE_KEY)) {
        isDarkThemeActive.value = e.matches;
        applyTheme(e.matches ? 'dark' : 'light');
      }
    });
  }
});
/**
 * 主题切换处理器：严格双向切换模式并持久化存储
 * 特殊处理：避免重复写入相同值，提升性能
 */
const handleThemeSwitch = () => {
  const newTheme = isDarkThemeActive.value ? 'light' : 'dark';
  if (newTheme === localStorage.getItem(THEME_PREFERENCE_KEY)) return;
  isDarkThemeActive.value = !isDarkThemeActive.value;
  applyTheme(newTheme);
  localStorage.setItem(THEME_PREFERENCE_KEY, newTheme);
  // 触发全局主题变更事件供其他模块监听
  window.dispatchEvent(new CustomEvent('theme-changed', { detail: { mode: newTheme } }));
};
</script>
<template>
  <div class="theme-switcher" @click="handleThemeSwitch">
    <Sun v-if="isDarkThemeActive" />
    <Moon v-else />
  </div>
</template>
<style scoped>
.theme-switcher {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  cursor: pointer;
  transition: all 0.25s cubic-bezier(0.23, 1, 0.32, 1);
  background: var(--el-bg-color);
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  color: var(--el-color-primary);
}
.theme-switcher:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px 0 rgba(0, 0, 0, 0.15);
}
.theme-switcher:active {
  transform: scale(0.95);
}
:root.dark .theme-switcher {
  background: #424242;
  color: #FFFFFF;
}
</style>