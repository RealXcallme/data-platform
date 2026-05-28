# API 请求和响应日志系统使用指南

## 概述

本项目已添加完整的 API 请求和响应日志系统，用于记录完整的请求处理过程，方便后续排查问题。

## 功能特性

### 1. 详细的日志记录
- **请求日志**：记录请求方法、路径、IP、请求头、查询参数、请求体等
- **响应日志**：记录响应状态码、响应时间、响应体等
- **异常日志**：记录错误堆栈信息
- **性能日志**：记录慢请求和中等请求的响应时间

### 2. 日志文件存储
所有日志文件存储在 `backend/logs/` 目录下：

- `api_requests.log`：API 请求和响应的详细日志
- `django.log`：Django 框架的常规日志
- `errors.log`：错误和异常的专用日志
- `performance.log`：性能监控相关日志

### 3. 日志轮转
日志文件自动轮转，防止单个文件过大：
- 单个文件最大 10 MB
- 保留 10 个备份文件

### 4. 请求追踪
每个请求都分配唯一的 `request_id`，便于追踪整个请求流程。

## 日志格式说明

### 日志行格式
```
时间戳 | 日志级别 | Logger名称 | 进程ID | 线程ID | 消息内容
```

### 示例
```
2026-05-25 07:54:37 | INFO     | api_logger           | 30788 | 36604 | [REQUEST] [884e350b-79f1-4183-80e9-64e3f1e973d3] {"request_id": "..."}
2026-05-25 07:54:37 | INFO     | api_logger           | 30788 | 36604 | [RESPONSE] [884e350b-79f1-4183-80e9-64e3f1e973d3] [0.45ms] {"request_id": "..."}
```

### 日志级别
- `DEBUG`：详细的调试信息
- `INFO`：常规信息
- `WARNING`：警告信息
- `ERROR`：错误信息
- `CRITICAL`：严重错误

## 配置说明

### 已添加的文件

1. **`backend/config/middleware.py`**
   - `APILoggingMiddleware`：API 请求和响应日志中间件
   - `RequestTimingMiddleware`：请求计时中间件

2. **`backend/config/settings.py`**
   - 完整的日志配置 `LOGGING`
   - 中间件注册

### 启用的中间件
```python
MIDDLEWARE = [
    ...
    'config.middleware.APILoggingMiddleware',
    'config.middleware.RequestTimingMiddleware',
]
```

## 日志示例

### 请求日志
```json
{
  "request_id": "884e350b-79f1-4183-80e9-64e3f1e973d3",
  "type": "REQUEST",
  "method": "GET",
  "path": "/api/v1/monitoring/system/heartbeat",
  "full_path": "/api/v1/monitoring/system/heartbeat",
  "client_ip": "127.0.0.1",
  "user_agent": "python-requests/2.32.5",
  "content_type": "text/plain",
  "content_length": "",
  "headers": {
    "Host": "127.0.0.1:8000",
    "User-Agent": "python-requests/2.32.5",
    ...
  },
  "query_params": {},
  "timestamp": "2026-05-25 07:54:37"
}
```

### 响应日志
```json
{
  "request_id": "884e350b-79f1-4183-80e9-64e3f1e973d3",
  "type": "RESPONSE",
  "method": "GET",
  "path": "/api/v1/monitoring/system/heartbeat",
  "status_code": 200,
  "content_type": "application/json",
  "duration_ms": 0.45,
  "headers": {"Content-Type": "application/json"},
  "timestamp": "2026-05-25 07:54:37",
  "response_body": {
    "code": 200,
    "message": "Heartbeat check successful",
    "data": {...},
    "timestamp": "2026-05-25T07:54:37.025443"
  }
}
```

### 异常日志
```json
{
  "request_id": "884e350b-79f1-4183-80e9-64e3f1e973d3",
  "type": "EXCEPTION",
  "method": "GET",
  "path": "/api/v1/monitoring/system/heartbeat",
  "exception_type": "ValueError",
  "exception_message": "Some error occurred",
  "stack_trace": "Traceback..."
}
```

## 如何排查问题

### 1. 查找特定请求
```bash
# 通过 request_id 搜索
grep "884e350b-79f1-4183-80e9-64e3f1e973d3" backend/logs/api_requests.log
```

### 2. 查找错误
```bash
# 查看错误日志
tail -f backend/logs/errors.log

# 搜索包含 ERROR 的行
grep "ERROR" backend/logs/api_requests.log
```

### 3. 查看性能问题
```bash
# 查看慢请求（超过 1 秒）
grep "SLOW_REQUEST" backend/logs/performance.log

# 查看中等请求（超过 500ms）
grep "MEDIUM_REQUEST" backend/logs/performance.log
```

### 4. 实时监控
```bash
# 实时查看 API 请求
tail -f backend/logs/api_requests.log

# 实时查看所有日志
tail -f backend/logs/*.log
```

## 高级配置

### 启用 SQL 日志
编辑 `settings.py`：
```python
LOGGING['loggers']['django.db.backends']['level'] = 'DEBUG'
```

### 调整日志级别
```python
# 生产环境：只记录 INFO 及以上
if not DEBUG:
    LOGGING['handlers']['console']['level'] = 'INFO'
    LOGGING['loggers']['api_logger']['level'] = 'INFO'
```

### 自定义日志格式
```python
LOGGING['formatters']['custom'] = {
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'datefmt': '%Y-%m-%d %H:%M:%S',
}
```

## 安全说明

- 敏感信息（如授权令牌、密码等）已被自动过滤
- 不记录用户的隐私信息
- 日志文件权限设置适当（仅管理员可读写）

## 注意事项

1. **磁盘空间监控**：定期检查日志目录的磁盘使用情况
2. **日志归档**：定期归档旧的日志文件
3. **安全审查**：定期审查日志，发现潜在的安全问题
4. **性能影响**：日志记录对性能影响很小，生产环境可以安全使用

## 验证测试

### 已测试通过的功能
- ✅ API 请求记录
- ✅ API 响应记录
- ✅ 响应时间测量
- ✅ 请求 ID 追踪
- ✅ 日志文件创建
- ✅ JSON 格式化
- ✅ 控制台和文件双输出

## 文件清单

- `backend/config/middleware.py`：日志中间件
- `backend/logs/`：日志目录
  - `api_requests.log`
  - `django.log`
  - `errors.log`
  - `performance.log`
- `docs/API_LOGGING_README.md`：本文件

---

日志系统已完整启用并运行！
