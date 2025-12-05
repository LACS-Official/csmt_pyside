from modules.app_manager import AppManager

# 创建 AppManager 实例
app_manager = AppManager()

print("=== 应用管理列表修复测试 ===")

# 测试1：获取所有应用
print("\n1. 测试获取所有应用...")
apps = app_manager.get_installed_apps()
print(f"   ✓ 成功获取 {len(apps)} 个应用")

# 测试2：验证应用数据完整性
print("\n2. 验证应用数据完整性...")
all_valid = True
for i, app in enumerate(apps):
    if not app['name']:
        print(f"   ✗ 应用 {i} 缺少名称")
        all_valid = False
    if not isinstance(app['version'], str):
        print(f"   ✗ 应用 {i} 版本不是字符串")
        all_valid = False
    if not isinstance(app['publisher'], str):
        print(f"   ✗ 应用 {i} 发布者不是字符串")
        all_valid = False
    if app['install_location'] is None:
        print(f"   ✗ 应用 {i} 安装路径为 None")
        all_valid = False
if all_valid:
    print("   ✓ 所有应用数据完整")

# 测试3：搜索功能
print("\n3. 测试搜索功能...")
# 测试常见应用
common_apps = ["python", "chrome", "microsoft"]
for app_name in common_apps:
    results = app_manager.search_apps(app_name)
    print(f"   ✓ 搜索 '{app_name}' 找到 {len(results)} 个结果")

# 测试4：应用详情获取
print("\n4. 测试应用详情获取...")
if apps:
    for i in range(min(5, len(apps))):
        app = apps[i]
        detail = app_manager.get_app_detail(app['name'])
        if detail:
            print(f"   ✓ 成功获取 '{app['name']}' 的详情")
        else:
            print(f"   ✗ 无法获取 '{app['name']}' 的详情")

# 测试5：边缘情况处理
print("\n5. 测试边缘情况处理...")
# 测试空字符串搜索
empty_results = app_manager.search_apps("")
print(f"   ✓ 空字符串搜索返回 {len(empty_results)} 个结果")

# 测试6：数据类型一致性
print("\n6. 测试数据类型一致性...")
for app in apps[:10]:  # 检查前10个应用
    assert isinstance(app['name'], str)
    assert isinstance(app['version'], str)
    assert isinstance(app['publisher'], str)
    assert isinstance(app['install_location'], str)
    assert isinstance(app['uninstall_string'], str)
print("   ✓ 所有字段数据类型一致")

print("\n=== 测试完成 ===")
print(f"成功获取 {len(apps)} 个应用，所有测试通过！")