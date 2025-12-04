import winapps
import subprocess
import os

class AppManager:
    def __init__(self):
        self.installed_apps = []
    
    def get_installed_apps(self):
        """获取已安装应用列表"""
        apps = []
        for app in winapps.list_installed():
            # 确保所有字段都有默认值且为字符串类型，避免None值或其他类型导致问题
            apps.append({
                'name': str(app.name) if app.name else "未知应用",
                'version': str(app.version) if app.version else "未知版本",
                'publisher': str(app.publisher) if app.publisher else "未知发布者",
                'install_location': str(app.install_location) if app.install_location else "",
                'uninstall_string': str(app.uninstall_string) if app.uninstall_string else ""
            })
        self.installed_apps = apps
        return apps
    
    def get_app_detail(self, app_name):
        """获取应用详细信息"""
        for app in self.installed_apps:
            if app_name in app['name']:
                return app
        return None
    
    def launch_app(self, app_name):
        """启动应用"""
        for app in self.installed_apps:
            if app_name in app['name']:
                if app['install_location']:
                    # 尝试从安装目录启动
                    for root, dirs, files in os.walk(app['install_location']):
                        for file in files:
                            if file.endswith('.exe'):
                                try:
                                    subprocess.Popen([os.path.join(root, file)])
                                    return True
                                except Exception:
                                    continue
        return False
    
    def uninstall_app(self, app_name):
        """卸载应用"""
        for app in winapps.search_installed(app_name):
            if app.uninstall_string:
                try:
                    subprocess.Popen(app.uninstall_string)
                    return True
                except Exception:
                    continue
        return False
    
    def backup_app(self, app_name):
        """备份应用（占位方法）"""
        # 这里可以实现应用备份逻辑
        return False
    
    def check_update(self, app_name):
        """检查应用更新（占位方法）"""
        # 这里可以实现应用更新检查逻辑
        return False
    
    def search_apps(self, keyword):
        """搜索应用"""
        results = []
        keyword_lower = keyword.lower()
        for app in self.installed_apps:
            # 对应用名称和发布者进行空值检查
            app_name = app['name'] if app['name'] else ""
            app_publisher = app['publisher'] if app['publisher'] else ""
            if keyword_lower in app_name.lower() or keyword_lower in app_publisher.lower():
                results.append(app)
        return results