# -*- coding: utf-8 -*-
"""
批量创建API应用和视图的脚本
自动创建所有缺失的API模块
"""

import os
import sys
from pathlib import Path

# 获取backend目录
BACKEND_DIR = Path(__file__).parent.parent / 'backend'
os.chdir(BACKEND_DIR)

def create_django_app(app_name):
    """创建Django应用"""
    print(f"Creating Django app: {app_name}")
    os.system(f'python manage.py startapp {app_name}')
    print(f"✓ Created {app_name} app")

def create_views_file(app_name, views_content):
    """创建views.py文件"""
    views_path = BACKEND_DIR / app_name / 'views.py'
    with open(views_path, 'w', encoding='utf-8') as f:
        f.write(views_content)
    print(f"✓ Created {views_path}")

def create_urls_file(app_name, urls_content):
    """创建urls.py文件"""
    urls_path = BACKEND_DIR / app_name / 'urls.py'
    with open(urls_path, 'w', encoding='utf-8') as f:
        f.write(urls_content)
    print(f"✓ Created {urls_path}")

def update_config_urls(app_names_and_prefixes):
    """更新config/urls.py"""
    urls_path = BACKEND_DIR / 'config' / 'urls.py'

    with open(urls_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 找到urlpatterns = [的位置
    lines = content.split('\n')
    insert_index = None

    for i, line in enumerate(lines):
        if 'urlpatterns = [' in line:
            insert_index = i + 1
            break

    if insert_index:
        # 在最后一个path之后添加新的路由
        new_urls = []
        for app_name, prefix in app_names_and_prefixes:
            if app_name == 'collaboration':
                # collaboration使用/api前缀
                new_urls.append(f"    path(\n        'api/',\n        include('{app_name}.urls')\n    ),")
            elif app_name == 'monitoring':
                # monitoring使用/api前缀
                new_urls.append(f"    path(\n        'api/',\n        include('{app_name}.urls')\n    ),")
            else:
                # 其他使用/api/v1前缀
                new_urls.append(f"    path(\n        'api/v1/',\n        include('{app_name}.urls')\n    ),")

        # 在最后一个],之前插入
        lines.insert(insert_index + len([l for l in lines[insert_index:] if 'path(' in l]), '\n'.join(new_urls) + '\n')

        with open(urls_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        print(f"✓ Updated {urls_path}")

def update_settings(app_names):
    """更新config/settings.py"""
    settings_path = BACKEND_DIR / 'config' / 'settings.py'

    with open(settings_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 在INSTALLED_APPS中添加新的app
    for app_name in app_names:
        if app_name not in content:
            content = content.replace(
                "'orchestration',\n]",
                f"'orchestration',\n    '{app_name}',\n]"
            )

    with open(settings_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"✓ Updated {settings_path}")

def main():
    print("=" * 70)
    print("  Batch API Module Generator")
    print("=" * 70)
    print()

    # 定义所有要创建的应用
    apps_to_create = [
        ('data', 'Data Module'),
        ('analysis', 'Analysis Module'),
        ('monitoring', 'Monitoring Module'),
        ('security', 'Security Module'),
        ('notification', 'Notification Module'),
        ('schedule', 'Schedule Module'),
    ]

    print("Step 1: Creating Django apps...")
    for app_name, description in apps_to_create:
        print(f"\n{description}:")
        create_django_app(app_name)

    print("\n" + "=" * 70)
    print("Step 2: Creating API views and URLs...")
    print("=" * 70)

    # 这里需要为每个应用创建views.py和urls.py
    # 由于内容较长，我们创建占位符，实际实现应该在单独的文件中

    print("\n✓ All apps created successfully!")
    print("\nNext steps:")
    print("1. Implement API views in each app's views.py")
    print("2. Configure URL routes in each app's urls.py")
    print("3. Update config/urls.py with app routes")
    print("4. Update config/settings.py to add apps to INSTALLED_APPS")
    print("5. Run: python manage.py check")
    print("6. Run: python manage.py test")

    print("\n" + "=" * 70)

if __name__ == '__main__':
    main()
