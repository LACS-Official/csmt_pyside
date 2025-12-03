import winreg
import subprocess
import os

class RegistryManager:
    def __init__(self):
        self.root_keys = {
            "HKEY_CLASSES_ROOT": winreg.HKEY_CLASSES_ROOT,
            "HKEY_CURRENT_USER": winreg.HKEY_CURRENT_USER,
            "HKEY_LOCAL_MACHINE": winreg.HKEY_LOCAL_MACHINE,
            "HKEY_USERS": winreg.HKEY_USERS,
            "HKEY_CURRENT_CONFIG": winreg.HKEY_CURRENT_CONFIG
        }
    
    def get_subkeys(self, key_path):
        """获取子键列表"""
        subkeys = []
        try:
            root_key_name, sub_path = key_path.split('\\', 1) if '\\' in key_path else (key_path, '')
            root_key = self.root_keys.get(root_key_name)
            if root_key:
                with winreg.OpenKey(root_key, sub_path, 0, winreg.KEY_READ) as key:
                    for i in range(winreg.QueryInfoKey(key)[0]):
                        subkeys.append(winreg.EnumKey(key, i))
        except Exception:
            pass
        return subkeys
    
    def get_values(self, key_path):
        """获取键值对列表"""
        values = []
        try:
            root_key_name, sub_path = key_path.split('\\', 1) if '\\' in key_path else (key_path, '')
            root_key = self.root_keys.get(root_key_name)
            if root_key:
                with winreg.OpenKey(root_key, sub_path, 0, winreg.KEY_READ) as key:
                    for i in range(winreg.QueryInfoKey(key)[1]):
                        name, value, type_code = winreg.EnumValue(key, i)
                        values.append({
                            'name': name if name else '(默认)',
                            'value': value,
                            'type': self._get_value_type(type_code)
                        })
        except Exception:
            pass
        return values
    
    def read_value(self, key_path, value_name):
        """读取指定键值"""
        try:
            root_key_name, sub_path = key_path.split('\\', 1) if '\\' in key_path else (key_path, '')
            root_key = self.root_keys.get(root_key_name)
            if root_key:
                with winreg.OpenKey(root_key, sub_path, 0, winreg.KEY_READ) as key:
                    value, type_code = winreg.QueryValueEx(key, value_name if value_name != '(默认)' else '')
                    return {
                        'value': value,
                        'type': self._get_value_type(type_code)
                    }
        except Exception:
            pass
        return None
    
    def write_value(self, key_path, value_name, value, value_type):
        """写入注册表值"""
        try:
            root_key_name, sub_path = key_path.split('\\', 1) if '\\' in key_path else (key_path, '')
            root_key = self.root_keys.get(root_key_name)
            if root_key:
                with winreg.OpenKey(root_key, sub_path, 0, winreg.KEY_WRITE) as key:
                    type_code = self._get_type_code(value_type)
                    winreg.SetValueEx(key, value_name if value_name != '(默认)' else '', 0, type_code, value)
                return True
        except Exception:
            pass
        return False
    
    def delete_value(self, key_path, value_name):
        """删除注册表值"""
        try:
            root_key_name, sub_path = key_path.split('\\', 1) if '\\' in key_path else (key_path, '')
            root_key = self.root_keys.get(root_key_name)
            if root_key:
                with winreg.OpenKey(root_key, sub_path, 0, winreg.KEY_WRITE) as key:
                    winreg.DeleteValue(key, value_name if value_name != '(默认)' else '')
                return True
        except Exception:
            pass
        return False
    
    def export_registry(self, key_path, file_path):
        """导出注册表项"""
        try:
            command = f'reg export "{key_path}" "{file_path}" /y'
            subprocess.run(command, shell=True, check=True)
            return True
        except Exception:
            pass
        return False
    
    def import_registry(self, file_path):
        """导入注册表项"""
        try:
            command = f'reg import "{file_path}"'
            subprocess.run(command, shell=True, check=True)
            return True
        except Exception:
            pass
        return False
    
    def _get_value_type(self, type_code):
        """获取值类型名称"""
        type_map = {
            winreg.REG_SZ: "字符串值",
            winreg.REG_EXPAND_SZ: "可扩展字符串值",
            winreg.REG_BINARY: "二进制值",
            winreg.REG_DWORD: "DWORD (32位) 值",
            winreg.REG_QWORD: "QWORD (64位) 值",
            winreg.REG_MULTI_SZ: "多字符串值",
            winreg.REG_FULL_RESOURCE_DESCRIPTOR: "资源列表",
            winreg.REG_RESOURCE_REQUIREMENTS_LIST: "资源需求列表"
        }
        return type_map.get(type_code, "未知类型")
    
    def _get_type_code(self, value_type):
        """获取值类型代码"""
        type_map = {
            "字符串值": winreg.REG_SZ,
            "可扩展字符串值": winreg.REG_EXPAND_SZ,
            "二进制值": winreg.REG_BINARY,
            "DWORD (32位) 值": winreg.REG_DWORD,
            "QWORD (64位) 值": winreg.REG_QWORD,
            "多字符串值": winreg.REG_MULTI_SZ
        }
        return type_map.get(value_type, winreg.REG_SZ)