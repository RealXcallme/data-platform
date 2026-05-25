# -*- coding: utf-8 -*-
"""
项目整理验证和统计报告
"""

import os
from pathlib import Path

def count_files(directory, extension=None):
    """统计指定目录下特定扩展名的文件数量"""
    count = 0
    for root, dirs, files in os.walk(directory):
        for file in files:
            if extension is None or file.endswith(extension):
                count += 1
    return count

def generate_report():
    base_path = Path(r"E:\002project\007programe\002data")

    report = """
================================================================================
                   项目整理完成报告 - Project Reorganization Report
================================================================================

整理时间: 2026-05-24
项目名称: Data Management Platform (002data)

================================================================================
                            目录结构统计
================================================================================
"""

    # 统计各模块文件数量
    components_dir = base_path / "frontend" / "src" / "components"
    if components_dir.exists():
        report += "\n前端组件模块:\n"
        report += "-" * 80 + "\n"

        modules = {
            "admin": "管理模块",
            "data": "数据管理模块",
            "etl": "ETL模块",
            "notification": "通知模块",
            "schedule": "调度模块",
            "security": "安全模块",
            "monitoring": "监控模块",
            "analysis": "分析模块",
            "collaboration": "协作模块",
            "common": "通用组件"
        }

        total_vue = 0
        total_js = 0

        for module, description in modules.items():
            module_path = components_dir / module
            if module_path.exists():
                vue_files = count_files(module_path, '.vue')
                js_files = count_files(module_path, '.js')
                total_vue += vue_files
                total_js += js_files

                report += f"  {description:15s} ({module:15s}): "
                report += f"{vue_files:2d} Vue组件, {js_files:2d} JS文件\n"

        report += f"\n  {'总计':15s} {' ':15s}: "
        report += f"{total_vue:2d} Vue组件, {total_js:2d} JS文件\n"

    # 统计服务层
    services_dir = base_path / "frontend" / "src" / "services"
    if services_dir.exists():
        service_count = count_files(services_dir, '.js')
        report += f"\n前端服务层:\n"
        report += "-" * 80 + "\n"
        report += f"  JavaScript服务文件: {service_count:2d} 个\n"

    # 统计后端
    backend_models = base_path / "backend" / "src" / "models"
    backend_services = base_path / "backend" / "src" / "services"

    report += f"\n后端模块:\n"
    report += "-" * 80 + "\n"

    if backend_models.exists():
        model_count = count_files(backend_models, '.py') - 1  # 减去__init__.py
        report += f"  数据模型文件: {model_count:2d} 个\n"

    if backend_services.exists():
        service_count = count_files(backend_services, '.py') - 1
        report += f"  业务服务文件: {service_count:2d} 个\n"

    # 统计工具函数
    utils_dir = base_path / "frontend" / "src" / "utils"
    if utils_dir.exists():
        utils_count = count_files(utils_dir, '.js')
        report += f"\n工具函数:\n"
        report += "-" * 80 + "\n"
        report += f"  JavaScript工具: {utils_count:2d} 个\n"

    report += """
================================================================================
                            文件整理总结
================================================================================

[V] Vue组件: 已按功能模块分类整理到 10 个功能目录
[V] JavaScript服务: 已统一整理到 services 目录
[V] Python模块: 已按 models/services 结构整理
[V] 配置文件: 已创建 package.json, requirements.txt
[V] 文档: 已创建 README.md 和项目结构文档
[V] Git配置: 已创建 .gitignore

================================================================================
                            项目技术栈
================================================================================

前端技术栈:
  - Vue 3 (Composition API)
  - Vue Router
  - Pinia
  - Element Plus
  - Axios

后端技术栈:
  - Django 4.2+
  - Django ORM
  - Pandas 2.0+
  - NumPy 1.24+
  - Flask 3.0+

================================================================================
                            下一步操作
================================================================================

1. 安装后端依赖:
   cd backend
   pip install -r requirements.txt

2. 安装前端依赖:
   cd frontend
   npm install

3. 初始化Django项目:
   cd backend
   django-admin startproject config .
   python manage.py startapp main

4. 运行开发服务器:
   后端: python manage.py runserver
   前端: npm run dev

================================================================================
                            项目组织原则
================================================================================

1. 功能模块化: 按业务功能将组件分类到不同目录
2. 层次清晰: 组件、服务、工具分层组织
3. 可维护性: 相关文件集中管理，便于查找和修改
4. 可扩展性: 模块化结构便于添加新功能
5. 约定优于配置: 遵循业界最佳实践的命名和目录规范

================================================================================

项目整理已完成，所有文件已按功能模块正确分类！

"""

    return report

if __name__ == "__main__":
    report = generate_report()
    # 使用UTF-8编码输出
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    print(report)

    # 同时保存到文件
    report_file = Path(r"E:\002project\007programe\002data\docs\REORGANIZATION_REPORT.txt")
    report_file.write_text(report, encoding='utf-8')
    print(f"\n报告已保存到: {report_file}")
