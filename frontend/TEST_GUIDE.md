# 单元测试说明

## 测试框架
- **Vitest** - 现代化的测试框架
- **Vue Test Utils** - Vue 3 官方测试工具库
- **jsdom** - DOM 环境模拟

## 测试文件位置
```
src/
├── components/
│   └── common/
│       ├── Button.spec.js      # Button 组件测试
│       ├── Card.spec.js        # Card 组件测试
│       ├── Input.spec.js       # Input 组件测试
│       └── Select.spec.js      # Select 组件测试
└── utils/
    └── utils.spec.js           # 工具函数测试
```

## 运行测试

### 运行所有测试
```bash
npm test
```

### 运行测试并监听变化（开发模式）
```bash
npm run test:watch
```

## 测试覆盖范围

### Button 组件测试 (11 tests)
- ✅ 渲染默认插槽内容
- ✅ 应用默认 primary 样式
- ✅ 支持多种变体 (primary, secondary, outline, danger, success, ghost)
- ✅ 支持多种尺寸 (sm, default, lg)
- ✅ 点击事件触发
- ✅ 禁用状态不触发点击
- ✅ 加载状态不触发点击
- ✅ 显示加载动画
- ✅ type 属性传递
- ✅ disabled 属性应用
- ✅ 基础类名应用

### Card 组件测试 (11 tests)
- ✅ 渲染默认插槽内容
- ✅ 显示标题
- ✅ 显示副标题
- ✅ 无标题时隐藏头部
- ✅ 显示 header 插槽
- ✅ 显示 footer 插槽
- ✅ 悬停效果类名
- ✅ 阴影类名应用
- ✅ 内边距类名应用
- ✅ 基础类名应用

### Input 组件测试 (17 tests)
- ✅ 渲染 input 元素
- ✅ 显示标签
- ✅ 显示占位符文本
- ✅ 输入时触发事件
- ✅ 显示前缀
- ✅ 显示后缀
- ✅ 显示清除按钮
- ✅ 清除按钮功能
- ✅ 显示错误信息
- ✅ 显示帮助文本
- ✅ 错误类名应用
- ✅ 禁用状态
- ✅ 只读状态
- ✅ type 属性
- ✅ focus 事件
- ✅ blur 事件

### Select 组件测试 (17 tests)
- ✅ 渲染 Select 组件
- ✅ 显示标签
- ✅ 显示占位符
- ✅ 显示选中选项
- ✅ 展开下拉菜单
- ✅ 点击外部关闭
- ✅ 选择选项触发事件
- ✅ change 事件触发
- ✅ 显示所有选项
- ✅ 选中状态高亮
- ✅ 选择后关闭菜单
- ✅ 禁用状态不打开
- ✅ 禁用样式应用
- ✅ 错误样式应用
- ✅ 错误信息显示
- ✅ 空选项数组处理

### 工具函数测试 (58 tests)
- ✅ formatDate - 日期格式化
- ✅ formatFileSize - 文件大小格式化
- ✅ generateId - ID生成
- ✅ deepClone - 深拷贝
- ✅ isEmpty - 空值判断
- ✅ validateEmail - 邮箱验证
- ✅ validatePhone - 手机号验证
- ✅ getStatusText - 状态文本转换
- ✅ getStatusClass - 状态样式类名
- ✅ sortBy - 数组排序
- ✅ groupBy - 数组分组
- ✅ truncateText - 文本截断
- ✅ parseQueryString - URL参数解析
- ✅ buildQueryString - URL参数构建
- ✅ debounce - 防抖函数
- ✅ throttle - 节流函数

## 测试结果
- **测试文件**: 5 个
- **测试用例**: 114 个
- **通过率**: 100%

## 添加新测试

### 组件测试示例
```javascript
import { mount } from '@vue/test-utils'
import MyComponent from '@/components/MyComponent.vue'

describe('MyComponent.vue', () => {
  test('renders correctly', () => {
    const wrapper = mount(MyComponent, {
      props: {
        title: 'Test Title'
      }
    })
    expect(wrapper.find('.my-class').exists()).toBe(true)
  })
})
```

### 工具函数测试示例
```javascript
import { myFunction } from '@/utils'

describe('myFunction', () => {
  test('returns expected result', () => {
    const result = myFunction('input')
    expect(result).toBe('expected')
  })
})
```

## 覆盖率报告
运行以下命令生成覆盖率报告：
```bash
npm test -- --coverage
```

报告将在 `coverage/` 目录生成，可使用浏览器打开查看详细覆盖情况。