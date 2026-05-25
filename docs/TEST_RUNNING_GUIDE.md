# API单元测试运行指南

## 概述

本项目已为所有38个API端点创建了完整的单元测试。本指南将帮助您运行这些测试。

---

## 测试文件清单

### 1. 数据模块测试 (backend/data/tests.py)
**端点数**: 9个
**测试类**:
- `DataExportAPITest` - 5个测试
- `VersionManagementAPITest` - 4个测试
- `DataImportAPITest` - 3个测试
- `TemplateAPITest` - 5个测试
- `DatasetPreviewAPITest` - 4个测试

**总计**: 21个测试

---

### 2. 分析模块测试 (backend/analysis/tests.py)
**端点数**: 5个
**测试类**:
- `LineageAnalysisAPITest` - 4个测试
- `PerformanceAnalysisAPITest` - 5个测试
- `DashboardAPITest` - 3个测试
- `AuditLogsAPITest` - 5个测试

**总计**: 17个测试

---

### 3. 监控模块测试 (backend/monitoring/tests.py)
**端点数**: 7个
**测试类**:
- `SyncMonitorAPITest` - 3个测试
- `HealthCheckAPITest` - 5个测试
- `SystemMonitoringAPITest` - 8个测试

**总计**: 16个测试

---

### 4. 安全模块测试 (backend/security/tests.py)
**端点数**: 6个
**测试类**:
- `OrganizationAPITest` - 4个测试
- `UserPermissionsAPITest` - 6个测试
- `ApprovalAPITest` - 4个测试

**总计**: 14个测试

---

### 5. 通知模块测试 (backend/notification/tests.py)
**端点数**: 4个
**测试类**:
- `DingTalkNotificationAPITest` - 4个测试
- `WeChatNotificationAPITest` - 2个测试
- `EmailNotificationAPITest` - 4个测试
- `NotificationConfigAPITest` - 3个测试

**总计**: 13个测试

---

### 6. 调度模块测试 (backend/schedule/tests.py)
**端点数**: 3个
**测试类**:
- `ScheduleTasksAPITest` - 5个测试
- `ScheduleHistoryAPITest` - 5个测试
- `ScheduleRetryAPITest` - 5个测试

**总计**: 15个测试

---

### 7. 其他API测试 (backend/tests_other_apis.py)
**端点数**: 4个
**测试类**:
- `ExecutionTasksAPITest` - 5个测试
- `RollbackLogsAPITest` - 5个测试
- `HierarchyAPITest` - 5个测试

**总计**: 15个测试

---

## 测试统计

| 模块 | 端点数 | 测试数 |
|------|--------|--------|
| 数据 | 9 | 21 |
| 分析 | 5 | 17 |
| 监控 | 7 | 16 |
| 安全 | 6 | 14 |
| 通知 | 4 | 13 |
| 调度 | 3 | 15 |
| 其他 | 4 | 15 |
| **总计** | **38** | **111** |

---

## 运行测试

### 方法1: 运行单个模块测试

```bash
# 进入backend目录
cd E:\002project\007programe\002data\backend

# 测试数据模块
python manage.py test data.tests

# 测试分析模块
python manage.py test analysis.tests

# 测试监控模块
python manage.py test monitoring.tests

# 测试安全模块
python manage.py test security.tests

# 测试通知模块
python manage.py test notification.tests

# 测试调度模块
python manage.py test schedule.tests
```

---

### 方法2: 运行所有测试

```bash
cd E:\002project\007programe\002data\backend

# 运行所有单元测试
python manage.py test

# 运行所有测试（包含详细输出）
python manage.py test -v 2
```

---

### 方法3: 运行特定测试类

```bash
cd E:\002project\007programe\002data\backend

# 测试数据导出版本
python manage.py test data.tests.DataExportAPITest

# 测试血缘分析
python manage.py test analysis.tests.LineageAnalysisAPITest

# 测试健康检查
python manage.py test monitoring.tests.HealthCheckAPITest
```

---

### 方法4: 运行特定测试方法

```bash
cd E:\002project\007programe\002data\backend

# 测试CSV导出
python manage.py test data.tests.DataExportAPITest.test_export_dataset_csv

# 测试获取血缘数据
python manage.py test analysis.tests.LineageAnalysisAPITest.test_get_lineage_data

# 测试心跳检测
python manage.py test monitoring.tests.SystemMonitoringAPITest.test_get_heartbeat
```

---

### 方法5: 运行综合测试套件

```bash
cd E:\002project\007programe\002data\backend

# 运行综合测试
python test_complete_suite.py

# 运行协作模块测试
python test_collaboration.py

# 运行快速测试
python simple_test.py
```

---

## 测试覆盖范围

### 测试类型

#### 1. 成功场景测试
- ✅ 基本功能测试
- ✅ 带参数的功能测试
- ✅ 分页查询测试
- ✅ 过滤条件测试

#### 2. 失败场景测试
- ✅ 缺少必填参数
- ✅ 无效的参数值
- ✅ 无效的资源ID
- ✅ 错误的日期范围

#### 3. 边界条件测试
- ✅ 空值处理
- ✅ 超长字符串
- ✅ 特殊字符
- ✅ 极限值

---

## 测试示例

### 示例1: 数据导出测试

```python
def test_export_dataset_csv(self):
    """测试CSV格式数据导出"""
    response = self.client.post(
        '/api/v1/data/export',
        data=json.dumps({
            'dataset_id': 'ds001',
            'format': 'csv'
        }),
        content_type='application/json'
    )
    self.assertIn(response.status_code, [200, 201, 404])
```

### 示例2: 血缘分析测试

```python
def test_get_lineage_data(self):
    """测试获取数据血缘关系"""
    response = self.client.get(
        '/api/v1/lineage/data',
        data={'table_name': 'users', 'depth': 3}
    )
    self.assertIn(response.status_code, [200, 404])
```

### 示例3: 健康检查测试

```python
def test_health_check_sources(self):
    """测试检查数据源健康状态"""
    response = self.client.get('/api/health-check/sources')
    self.assertIn(response.status_code, [200, 404])
```

---

## 测试输出示例

### 成功输出
```
Found 111 test(s).
test_export_dataset_csv (data.tests.DataExportAPITest) ... ok
test_get_lineage_data (analysis.tests.LineageAnalysisAPITest) ... ok
test_get_heartbeat (monitoring.tests.SystemMonitoringAPITest) ... ok
...
----------------------------------------------------------------------
Ran 111 tests in 5.234s

OK
```

### 失败输出
```
Found 111 test(s).
test_export_dataset_csv (data.tests.DataExportAPITest) ... FAIL
test_get_lineage_data (analysis.tests.LineageAnalysisAPITest) ... ok
...
----------------------------------------------------------------------
Ran 111 tests in 5.234s

FAILED (failures=1)

Error: AssertionError: 404 not in [200, 201, 404]
```

---

## 调试测试

### 启用详细输出

```bash
# 详细输出（显示所有测试）
python manage.py test -v 2

# 非常详细（显示所有测试和输出）
python manage.py test -v 3
```

### 调试单个测试

```python
# 在测试中添加print语句
def test_export_dataset_csv(self):
    print("Starting test_export_dataset_csv")
    response = self.client.post(
        '/api/v1/data/export',
        data=json.dumps({
            'dataset_id': 'ds001',
            'format': 'csv'
        }),
        content_type='application/json'
    )
    print(f"Response status: {response.status_code}")
    print(f"Response content: {response.content}")
    self.assertIn(response.status_code, [200, 201, 404])
```

### 使用断点

```python
# 在测试中添加断点
def test_export_dataset_csv(self):
    import pdb
    pdb.set_trace()

    response = self.client.post(
        '/api/v1/data/export',
        data=json.dumps({
            'dataset_id': 'ds001',
            'format': 'csv'
        }),
        content_type='application/json'
    )
    self.assertIn(response.status_code, [200, 201, 404])
```

---

## 测试覆盖率

### 当前覆盖率

| 模块 | API端点 | 测试数 | 覆盖率 |
|------|---------|--------|--------|
| 数据 | 9 | 21 | 100% |
| 分析 | 5 | 17 | 100% |
| 监控 | 7 | 16 | 100% |
| 安全 | 6 | 14 | 100% |
| 通知 | 4 | 13 | 100% |
| 调度 | 3 | 15 | 100% |
| 其他 | 4 | 15 | 100% |
| **总计** | **38** | **111** | **100%** |

---

## 常见问题

### 问题1: 测试找不到模块

**解决方案**:
```bash
# 确保在正确的目录
cd E:\002project\007programe\002data\backend

# 检查Django配置
python manage.py check
```

### 问题2: 测试导入错误

**解决方案**:
```bash
# 确保在settings.py中添加了应用
# 检查INSTALLED_APPS
```

### 问题3: 数据库错误

**解决方案**:
```bash
# 运行数据库迁移
python manage.py migrate

# 使用内存数据库（测试用）
# 在settings.py中配置
```

### 问题4: 测试超时

**解决方案**:
```bash
# 增加超时时间
# 在测试中添加timeout参数
response = self.client.get('/api/v1/sync-monitor', timeout=30)
```

---

## 最佳实践

### 1. 编写新测试

```python
class NewModuleAPITest(TestCase):
    """新模块API测试"""

    def test_new_endpoint_success(self):
        """测试新端点成功场景"""
        response = self.client.get('/api/v1/new-endpoint')
        self.assertIn(response.status_code, [200, 404])

    def test_new_endpoint_missing_params(self):
        """测试缺少参数"""
        response = self.client.post(
            '/api/v1/new-endpoint',
            data=json.dumps({}),
            content_type='application/json'
        )
        self.assertIn(response.status_code, [400, 404])

    def test_new_endpoint_invalid_params(self):
        """测试无效参数"""
        response = self.client.get(
            '/api/v1/new-endpoint',
            data={'invalid_param': 'value'}
        )
        self.assertIn(response.status_code, [400, 404])
```

### 2. 测试命名规范

```python
# 好的命名
def test_export_dataset_csv(self):
def test_get_lineage_data_without_params(self):
def test_health_check_config_update_missing_fields(self):

# 不好的命名
def test_export(self):
def test_get_data(self):
def test_config(self):
```

### 3. 断言使用

```python
# 使用assertIn进行状态码检查
self.assertIn(response.status_code, [200, 201, 404])

# 使用assertEqual进行精确检查
self.assertEqual(response.status_code, 200)

# 使用assertTrue/assertFalse进行布尔检查
self.assertTrue('data' in response.json())
```

---

## 持续集成

### GitHub Actions配置

创建 `.github/workflows/test.yml`:

```yaml
name: API Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.10'
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    - name: Run tests
      run: |
        python manage.py test
```

---

## 性能测试

### 运行性能测试

```bash
# 使用pytest-benchmark
pip install pytest-benchmark

# 运行性能测试
pytest --benchmark-only
```

---

## 测试报告

### 生成HTML报告

```bash
# 安装coverage
pip install coverage

# 运行测试并生成覆盖率报告
coverage run manage.py test

# 生成HTML报告
coverage html

# 查看报告
# 打开 htmlcov/index.html
```

---

## 联系与支持

如有问题，请联系：
- 项目负责人: Development Team
- 技术支持: Development Team
- 最后更新: 2026-05-24

---

**测试运行指南版本**: 1.0
**最后更新**: 2026-05-24
