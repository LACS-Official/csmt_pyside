import json
import os

class SettingsManager:
    def __init__(self):
        self.settings_file = os.path.join(os.path.dirname(__file__), '../config/settings.json')
        self.settings = self._load_settings()
    
    def _load_settings(self):
        """加载设置"""
        default_settings = {
            'auto_refresh': True,
            'real_time_monitor': True,
            'notifications': False,
            'theme': 'light',
            'refresh_interval': 2,
            'history_duration': 5,
            'network_unit': 'KB/s'
        }
        
        try:
            # 确保配置目录存在
            os.makedirs(os.path.dirname(self.settings_file), exist_ok=True)
            
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                # 合并默认设置和加载的设置
                return {**default_settings, **loaded_settings}
        except Exception:
            pass
        
        return default_settings
    
    def save_settings(self):
        """保存设置"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=4, ensure_ascii=False)
            return True
        except Exception:
            return False
    
    def get_setting(self, key, default=None):
        """获取单个设置项"""
        return self.settings.get(key, default)
    
    def set_setting(self, key, value):
        """设置单个设置项"""
        self.settings[key] = value
        return self.save_settings()
    
    def apply_settings(self):
        """应用设置"""
        # 这里可以添加需要立即生效的设置逻辑
        return True
    
    def reset_settings(self):
        """重置为默认设置"""
        self.settings = {
            'auto_refresh': True,
            'real_time_monitor': True,
            'notifications': False,
            'theme': 'light',
            'refresh_interval': 2,
            'history_duration': 5,
            'network_unit': 'KB/s'
        }
        return self.save_settings()
    
    def get_all_settings(self):
        """获取所有设置"""
        return self.settings.copy()