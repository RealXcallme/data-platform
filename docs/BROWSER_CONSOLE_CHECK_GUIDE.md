# 浏览器控制台错误检查指南

## 🚀 如何打开浏览器控制台

### 方法1: 使用快捷键
- **Chrome/Edge**: `F12` 或 `Ctrl + Shift + I` (Windows) / `Cmd + Option + I` (Mac)
- **Firefox**: `F12` 或 `Ctrl + Shift + I` (Windows) / `Cmd + Option + I` (Mac)

### 方法2: 右键菜单
1. 在页面上右键点击
2. 选择"检查"（Inspect）
3. 切换到"Console"（控制台）标签

---

## 🎯 需要检查的内容

### 1. 控制台错误 (Console Errors)
查找红色❌标记的错误：
- ❌ `Error:` 开头的错误
- ❌ `Uncaught` 开头的错误
- ❌ `Failed to load` 错误

### 2. 网络请求错误 (Network Errors)
查找红色❌的网络请求：
- ❌ 404 Not Found - 资源不存在
- ❌ 500 Internal Server Error - 服务器错误
- ❌ CORS 错误 - 跨域问题

### 3. 警告信息 (Warnings)
查找黄色⚠️警告：
- ⚠️ `Warning:` 开头的警告
- ⚠️ 弃用警告 (deprecated)

---

## 🔍 常见错误及解决方案

### 错误1: CORS 跨域错误
```
Access to XMLHttpRequest at 'http://localhost:8000/api/...'
from origin 'http://localhost:8081' has been blocked by CORS policy
```

**解决方案**:
- 确保后端已配置 CORS
- 检查 `backend/config/settings.py` 中的 CORS 配置

### 错误2: 404 Not Found
```
GET http://localhost:8000/api/v1/announcements/list 404 (Not Found)
```

**解决方案**:
- 检查后端URL路由配置
- 确认API端点已实现

### 错误3: 模块加载错误
```
Failed to load resource: net::ERR_CONNECTION_REFUSED
```

**解决方案**:
- 确保后端服务器正在运行
- 检查端口是否正确

### 错误4: JavaScript语法错误
```
Uncaught SyntaxError: Unexpected token 'export'
```

**解决方案**:
- 检查 `src/utils/api.js` 文件
- 确保使用正确的ES6语法

### 错误5: Vue警告
```
[Vue warn]: Cannot find element: #app
```

**解决方案**:
- 检查 `index.html` 中是否有 `<div id="app">`
- 确保main.js正确挂载

---

## 📋 检查清单

打开浏览器控制台后，请检查以下内容：

### Phase 1: 页面加载错误
- [ ] 是否有红色错误信息？
- [ ] 页面是否正常显示？
- [ ] 是否有404资源错误？

### Phase 2: JavaScript错误
- [ ] 是否有"Uncaught"错误？
- [ ] 是否有"Cannot read property"错误？
- [ ] 是否有"undefined"相关错误？

### Phase 3: API调用错误
- [ ] 是否有Failed to fetch错误？
- [ ] 是否有CORS错误？
- [ ] 是否有网络请求失败？

### Phase 4: Vue框架错误
- [ ] 是否有Vue警告？
- [ ] 组件是否正常渲染？
- [ ] 是否有props验证失败？

---

## 🛠️ 快速诊断

### 在控制台中执行以下命令

#### 1. 检查API客户端
```javascript
// 检查API客户端是否存在
console.log('API Client:', typeof api);
console.log('API Methods:', Object.keys(api));
```

#### 2. 测试API调用
```javascript
// 测试公告列表API
api.get('/announcements/list').then(data => {
  console.log('API Success:', data);
}).catch(err => {
  console.error('API Error:', err);
});
```

#### 3. 检查Vue实例
```javascript
// 检查Vue是否正确挂载
console.log('Vue app:', document.getElementById('app').__vue_app__);
```

#### 4. 检查localStorage
```javascript
// 检查Token
console.log('JWT Token:', localStorage.getItem('mle_jwt'));
console.log('Token exists:', !!localStorage.getItem('mle_jwt'));
```

---

## 📝 记录发现的问题

请在控制台中记录以下信息：

1. **错误类型**: (JavaScript/API/Vue/CORS)
2. **错误信息**: 完整的错误文本
3. **发生位置**: 文件名和行号
4. **触发条件**: 如何重现该错误
5. **影响范围**: 哪些功能受影响

---

## 🎯 预期的正常状态

### 页面加载时
- ✅ 无红色错误
- ✅ 页面正常显示
- ✅ 无404资源错误

### API调用时
- ✅ Network面板显示请求成功 (200/201)
- ✅ 无CORS错误
- ✅ 控制台无Failed to fetch

### Vue组件
- ✅ 无Vue警告
- ✅ 组件正常渲染
- ✅ Props传递正确

---

## 🚨 紧急错误标志

如果看到以下错误，请立即报告：

1. ❌ `Uncaught ReferenceError: api is not defined`
2. ❌ `Access to XMLHttpRequest at '...' from origin '...' has been blocked by CORS policy`
3. ❌ `Failed to load resource: the server responded with a status of 500`
4. ❌ `Cannot read property 'xxx' of undefined`
5. ❌ `SyntaxError: Unexpected token`

---

## 📞 获取帮助

如果发现错误，请提供：
1. 完整的错误信息截图
2. 错误发生的页面
3. 触发错误的操作
4. 浏览器类型和版本
5. 控制台中的完整错误堆栈

---

**最后更新**: 2026-05-24
