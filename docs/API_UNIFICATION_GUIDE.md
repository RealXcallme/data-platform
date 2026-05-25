# 前端API统一迁移指南

## 概述

本项目已完成API调用方式的统一，使用统一的API客户端进行所有网络请求。

## 已完成的工作

### 1. 统一API客户端 (`src/utils/api.js`)

新创建的统一API客户端具有以下特性：
- 统一的 `baseURL: '/api/v1'`
- 统一的认证处理（支持多个token存储位置）
- 统一的错误处理和拦截
- 统一的请求超时和headers设置
- 方便的工具函数（`setAuthToken`, `getCurrentUser`, `formatError`）

### 2. 代理配置更新 (`vue.config.js`)

已更新代理配置，将所有 `/api` 请求正确转发到后端：
```javascript
proxy: {
  '/api': {
    target: 'http://localhost:8000',
    changeOrigin: true,
    secure: false
  }
}
```

### 3. 服务文件更新

已更新以下服务文件使用新的API客户端：
- `AnnouncementService.js` - 公告服务
- `SharingService.js` - 共享服务（已在使用）

## 如何迁移其他服务文件

### 迁移步骤

1. **在文件顶部导入统一API客户端**
```javascript
import api from '../utils/api'
```

2. **移除旧的axios导入和配置**
删除或注释掉以下内容：
```javascript
import axios from 'axios'
const g_xxx_api_client = axios.create({...})
```

3. **替换API调用**

| 旧写法 | 新写法 |
|--------|--------|
| `axios.get(url)` | `api.get(url)` |
| `axios.post(url, data)` | `api.post(url, data)` |
| `axios.put(url, data)` | `api.put(url, data)` |
| `axios.delete(url)` | `api.delete(url)` |
| `g_xxx_api_client.get(url)` | `api.get(url)` |

4. **统一API路径**

确保所有API路径去掉 `/api/v1` 前缀（因为baseURL已经设置）：

| 旧路径 | 新路径 |
|--------|--------|
| `/api/v1/announcements/list` | `/announcements/list` |
| `/v1/audit/logs` | `/audit/logs` |
| `/api/current-user` | `/current-user` |

5. **简化响应处理**

新的API客户端已自动处理响应数据，无需使用 `response.data`：

```javascript
// 旧写法
const response = await axios.get('/api/v1/announcements/list');
const data = response.data;

// 新写法
const data = await api.get('/announcements/list');
```

6. **使用工具函数**

```javascript
// 设置token
api.setAuthToken('your_token');

// 获取当前用户
const userId = api.getCurrentUser();
```

## API路径统一规范

### 规范说明

所有API调用必须遵循以下规范：
1. **使用 `/api/v1` 前缀**（通过baseURL自动添加）
2. **路径使用驼峰或下划线命名**，保持一致
3. **RESTful设计原则**
4. **GET请求参数使用params**
5. **POST/PUT请求参数使用data**

### 正确示例

```javascript
// 正确
await api.get('/announcements/list', { page: 1, page_size: 10 });
await api.post('/announcements', { title: 'Hello', content: 'World' });
await api.put('/announcements/123', { title: 'Updated' });
await api.delete('/announcements/123');

// 注意：实际请求会自动发送到 /api/v1/announcements/list
```

### 错误示例

```javascript
// 错误：重复前缀
await api.get('/api/v1/announcements/list');

// 错误：使用绝对URL
await api.get('http://localhost:8000/api/v1/announcements/list');

// 错误：直接使用axios
await axios.get('/api/v1/announcements/list');
```

## 测试验证

### 测试API连接

```bash
# 启动后端服务器
cd backend
python manage.py runserver 8000

# 启动前端服务器
cd ../frontend
npm run serve
```

### 测试示例代码

```javascript
// 在浏览器控制台中测试
import api from './src/utils/api';

// 测试公告列表
api.get('/announcements/list').then(data => {
  console.log('公告列表:', data);
}).catch(err => {
  console.error('错误:', err);
});
```

## 常见问题

### Q1: Token在哪里存储？

A: API客户端会优先从 `mle_jwt` 获取，没有则从 `token` 获取。两者都支持。

### Q2: 如何处理特殊请求（上传文件等）？

A: 使用 `api.upload()` 方法：

```javascript
await api.upload('/import/upload', file);
```

### Q3: 需要自定义headers怎么办？

A: 可以通过第三个参数传入：

```javascript
await api.get('/some/path', params, { headers: { 'X-Custom': 'value' } });
```

### Q4: 如何获取原始的axios实例？

A: 可以从 `api.apiClient` 获取：

```javascript
import { apiClient } from '../utils/api';
```

## 已迁移的文件

✅ `src/services/AnnouncementService.js`  
✅ `src/services/SharingService.js`

## 待迁移的文件（26个）

需要检查并可能需要更新的服务文件：
1. PerformanceService.js
2. CredentialService.js
3. QualityService.js
4. TemplateService.js
5. IsolationService.js
6. DataBindingService.js
7. MonitoringService.js
8. LineageService.js
9. PreviewService.js
10. ScheduleService.js
11. BatchService.js
12. HierarchyService.js
13. NotificationService.js
14. AuthorizationService.js
15. TaskService.js
16. DebuggerService.js
17. CommentService.js
18. ExportService.js
19. VersionService.js
20. SSOService.js
21. ExecutionService.js
22. AuditService.js
23. FilterService.js
24. PermissionService.js
25. OrchestrationService.js

## 下一步

1. 逐个检查待迁移的文件，使用上述步骤进行迁移
2. 测试所有功能是否正常
3. 更新相关文档
4. 进行集成测试

## 检查清单

- [ ] 所有服务文件已导入统一API客户端
- [ ] 所有API路径已统一（去掉重复前缀）
- [ ] 已移除旧的axios实例创建代码
- [ ] 所有响应处理已简化
- [ ] 使用了统一的工具函数
- [ ] 已测试所有主要功能
- [ ] 已更新相关文档

---

**最后更新日期**: 2026-05-24
**文档版本**: 1.0
