import psutil
import platform
import subprocess
import re

class SystemInfo:
    def __init__(self):
        pass
    
    def get_cpu_info(self):
        """获取CPU信息"""
        cpu_info = {
            'name': platform.processor(),
            'usage': psutil.cpu_percent(interval=0.1)
        }
        return cpu_info
    
    def get_memory_info(self):
        """获取内存信息"""
        mem = psutil.virtual_memory()
        mem_info = {
            'total': round(mem.total / (1024 ** 3), 2),
            'used': round(mem.used / (1024 ** 3), 2),
            'usage': mem.percent
        }
        return mem_info
    
    def get_disk_info(self):
        """获取存储信息"""
        disk = psutil.disk_usage('/')
        disk_info = {
            'total': round(disk.total / (1024 ** 3), 2),
            'used': round(disk.used / (1024 ** 3), 2),
            'usage': disk.percent
        }
        return disk_info
    
    def get_gpu_info(self):
        """获取显卡信息"""
        gpu_info = {'name': '未知'}
        try:
            if platform.system() == 'Windows':
                result = subprocess.run(['wmic', 'path', 'win32_videocontroller', 'get', 'name'], 
                                       capture_output=True, text=True)
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:
                    gpu_info['name'] = lines[1].strip()
            elif platform.system() == 'Linux':
                result = subprocess.run(['lspci', '-vnn', '|', 'grep', '-i', 'vga'], 
                                       capture_output=True, text=True, shell=True)
                gpu_info['name'] = result.stdout.strip()
        except Exception:
            pass
        return gpu_info
    
    def get_uptime(self):
        """获取系统运行时间"""
        uptime_seconds = psutil.boot_time()
        current_time = psutil.time.time()
        uptime = current_time - uptime_seconds
        
        days = int(uptime // (24 * 3600))
        hours = int((uptime % (24 * 3600)) // 3600)
        minutes = int((uptime % 3600) // 60)
        seconds = int(uptime % 60)
        
        return f"{days}天 {hours}小时 {minutes}分钟 {seconds}秒"
    
    def get_process_list(self):
        """获取进程列表"""
        processes = []
        for proc in psutil.process_iter(['name', 'pid', 'cpu_percent', 'memory_info']):
            try:
                proc_info = proc.info
                processes.append({
                    'name': proc_info['name'],
                    'pid': proc_info['pid'],
                    'cpu_usage': round(proc_info['cpu_percent'], 1) if proc_info['cpu_percent'] else 0,
                    'memory_usage': round(proc_info['memory_info'].rss / (1024 ** 2), 1)
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        # 按CPU占用率排序，只显示前50个进程
        processes.sort(key=lambda x: x['cpu_usage'], reverse=True)
        return processes[:50]