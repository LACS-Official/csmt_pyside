import psutil
import platform
import subprocess
import re

class SystemInfo:
    def __init__(self):
        import time
        self.previous_net_io = psutil.net_io_counters()
        self.previous_time = time.time()
    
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
    
    def get_all_disk_info(self):
        """获取所有磁盘信息"""
        disk_info_list = []
        for partition in psutil.disk_partitions(all=False):
            if partition.fstype in ['NTFS', 'FAT32', 'exFAT']:  # 只显示常见的Windows文件系统
                try:
                    disk_usage = psutil.disk_usage(partition.mountpoint)
                    disk_info = {
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'fstype': partition.fstype,
                        'total': round(disk_usage.total / (1024 ** 3), 2),
                        'used': round(disk_usage.used / (1024 ** 3), 2),
                        'free': round(disk_usage.free / (1024 ** 3), 2),
                        'usage': disk_usage.percent
                    }
                    disk_info_list.append(disk_info)
                except (PermissionError, FileNotFoundError):
                    continue
        return disk_info_list
    
    def get_gpu_info(self):
        """获取显卡信息"""
        gpus_info = []
        try:
            if platform.system() == 'Windows':
                # 尝试使用WMIC命令获取显卡信息
                try:
                    # 尝试使用完整路径或直接命令
                    for cmd_path in ['wmic', r'C:\Windows\System32\wbem\wmic.exe']:
                        result = subprocess.run([cmd_path, 'path', 'win32_videocontroller', 'get', 'name'], 
                                               capture_output=True, text=True, timeout=5)
                        if result.returncode == 0:
                            lines = result.stdout.strip().split('\n')
                            # 跳过标题行，处理所有显卡信息
                            for line in lines[1:]:
                                line = line.strip()
                                if line:
                                    gpus_info.append({'name': line})
                            break
                except Exception:
                    # 如果WMIC失败，尝试使用dxdiag命令获取显卡信息
                    try:
                        result = subprocess.run(['dxdiag', '/t', 'dxdiag.txt'], 
                                               capture_output=True, text=True, timeout=10)
                        if result.returncode == 0:
                            with open('dxdiag.txt', 'r') as f:
                                content = f.read()
                            # 查找显卡信息
                            gpu_sections = content.split('Card name:')
                            for section in gpu_sections[1:]:
                                gpu_name = section.split('\n')[0].strip()
                                if gpu_name:
                                    gpus_info.append({'name': gpu_name})
                            # 删除临时文件
                            import os
                            if os.path.exists('dxdiag.txt'):
                                os.remove('dxdiag.txt')
                    except Exception:
                        # 如果dxdiag也失败，尝试使用PowerShell
                        try:
                            result = subprocess.run([
                                'powershell', '-Command', 
                                'Get-WmiObject -Class Win32_VideoController | Select-Object -ExpandProperty Name'
                            ], capture_output=True, text=True, timeout=5)
                            if result.returncode == 0:
                                for line in result.stdout.strip().split('\n'):
                                    line = line.strip()
                                    if line:
                                        gpus_info.append({'name': line})
                        except Exception:
                            pass
            elif platform.system() == 'Linux':
                # 使用更可靠的方式获取所有显卡信息
                result = subprocess.run(['lspci'], capture_output=True, text=True, check=True)
                for line in result.stdout.strip().split('\n'):
                    if 'VGA' in line or '3D' in line:
                        # 提取显卡名称
                        gpu_name = line.split(':')[-1].strip()
                        gpus_info.append({'name': gpu_name})
        except Exception as e:
            print(f"获取显卡信息失败: {e}")
        
        # 如果没有获取到显卡信息，返回未知
        if not gpus_info:
            gpus_info.append({'name': '未知'})
        
        # 对于混合配置，将所有显卡信息合并显示
        if len(gpus_info) > 1:
            combined_name = '; '.join([gpu['name'] for gpu in gpus_info])
            return {'name': combined_name}
        else:
            return gpus_info[0]
    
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
    
    def get_network_traffic(self):
        """获取网络流量"""
        import time
        current_net_io = psutil.net_io_counters()
        current_time = time.time()
        
        time_diff = current_time - self.previous_time
        if time_diff == 0:
            return {'upload': 0, 'download': 0}
        
        upload_speed = (current_net_io.bytes_sent - self.previous_net_io.bytes_sent) / time_diff / 1024
        download_speed = (current_net_io.bytes_recv - self.previous_net_io.bytes_recv) / time_diff / 1024
        
        self.previous_net_io = current_net_io
        self.previous_time = current_time
        
        return {
            'upload': round(upload_speed, 2),
            'download': round(download_speed, 2)
        }