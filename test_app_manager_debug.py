from modules.app_manager import AppManager
import json

# 创建 AppManager 实例
app_manager = AppManager()

# 测试获取已安装应用
print("测试获取已安装应用...")
apps = app_manager.get_installed_apps()
print(f"共找到 {len(apps)} 个已安装应用")

# 检查应用列表中的空值或格式问题
print("\n检查应用数据完整性...")
problematic_apps = []
for i, app in enumerate(apps):
    # 检查必填字段是否存在
    if not app.get('name'):
        problematic_apps.append((i, "缺少名称", app))
    # 检查是否有None值
    for key, value in app.items():
        if value is None:
            problematic_apps.append((i, f"{key}字段为None", app))

print(f"发现 {len(problematic_apps)} 个有问题的应用条目")
if problematic_apps:
    print("\n前5个有问题的应用：")
    for i, reason, app in problematic_apps[:5]:
        print(f"应用 {i}: {reason} - {app}")

# 测试搜索功能的边缘情况
print("\n测试搜索功能的边缘情况...")
# 测试空字符串搜索
empty_search = app_manager.search_apps("")
print(f"空字符串搜索结果: {len(empty_search)}")
# 测试特殊字符搜索
special_search = app_manager.search_apps("@#$%")
print(f"特殊字符搜索结果: {len(special_search)}")

# 检查应用详情获取
print("\n检查应用详情获取...")
if apps:
    # 测试第一个应用
    first_app = apps[0]
    detail = app_manager.get_app_detail(first_app['name'])
    print(f"第一个应用详情获取: {detail is not None}")
    
    # 测试搜索结果的应用详情
    search_result = app_manager.search_apps("python")
    if search_result:
        search_detail = app_manager.get_app_detail(search_result[0]['name'])
        print(f"搜索结果应用详情获取: {search_detail is not None}")

# 测试应用启动功能的边缘情况
print("\n测试应用启动功能的边缘情况...")
# 测试没有安装路径的应用
no_path_apps = [app for app in apps if not app.get('install_location')]
print(f"没有安装路径的应用数量: {len(no_path_apps)}")

print("\n调试完成！")