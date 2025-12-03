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
            apps.append({
                'name': app.name,
                'version': app.version,
                'publisher': app.publisher,
                'install_location': app.install_location,
                'uninstall_string': app.uninstall_string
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
    
    def search_apps(self, keyword):
        """搜索应用"""
        results = []
        for app in self.installed_apps:
            if keyword.lower() in app['name'].lower() or keyword.lower() in app['publisher'].lower():
                results.append(app)
        return results