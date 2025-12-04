from modules.app_manager import AppManager

# 创建 AppManager 实例
app_manager = AppManager()

# 测试获取已安装应用
print("测试获取已安装应用...")
apps = app_manager.get_installed_apps()
print(f"共找到 {len(apps)} 个已安装应用")

# 打印前5个应用的详细信息
print("\n前5个应用的详细信息：")
for i, app in enumerate(apps[:5]):
    print(f"\n应用 {i+1}:")
    print(f"  名称: {app['name']}")
    print(f"  版本: {app['version'] if app['version'] else '未知'}")
    print(f"  发布者: {app['publisher'] if app['publisher'] else '未知'}")
    print(f"  安装路径: {app['install_location'] if app['install_location'] else '未知'}")
    print(f"  卸载命令: {app['uninstall_string'] if app['uninstall_string'] else '未知'}")

# 测试搜索功能
print("\n\n测试搜索功能...")
search_results = app_manager.search_apps("python")
print(f"搜索 'python' 找到 {len(search_results)} 个应用")

# 测试获取应用详情
if apps:
    print("\n\n测试获取应用详情...")
    app_detail = app_manager.get_app_detail(apps[0]['name'])
    if app_detail:
        print(f"应用详情：")
        print(f"  名称: {app_detail['name']}")
        print(f"  版本: {app_detail['version'] if app_detail['version'] else '未知'}")
        print(f"  发布者: {app_detail['publisher'] if app_detail['publisher'] else '未知'}")
        print(f"  安装路径: {app_detail['install_location'] if app_detail['install_location'] else '未知'}")
        print(f"  卸载命令: {app_detail['uninstall_string'] if app_detail['uninstall_string'] else '未知'}")

# 测试备份和检查更新功能（占位方法）
if apps:
    print("\n\n测试备份和检查更新功能...")
    backup_result = app_manager.backup_app(apps[0]['name'])
    print(f"备份应用结果: {backup_result}")
    update_result = app_manager.check_update(apps[0]['name'])
    print(f"检查更新结果: {update_result}")

print("\n\n所有测试完成！")
