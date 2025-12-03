import psutil
import subprocess
import platform
import os
import time

class SystemManager:
    def __init__(self):
        self.previous_net_io = psutil.net_io_counters()
        self.previous_time = time.time()
    
    def get_process_list(self):
        """获取进程列表"""
        processes = []
        for proc in psutil.process_iter(['name', 'pid', 'cpu_percent', 'memory_info']):
            try:
                proc_info = proc.info
                # 只添加活跃进程，减少数据量
                if proc_info['cpu_percent'] is not None and proc_info['cpu_percent'] > 0:
                    processes.append({
                        'name': proc_info['name'],
                        'pid': proc_info['pid'],
                        'cpu_usage': round(proc_info['cpu_percent'], 1) if proc_info['cpu_percent'] else 0,
                        'memory_usage': round(proc_info['memory_info'].rss / (1024 ** 2), 1)
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        processes.sort(key=lambda x: x['cpu_usage'], reverse=True)
        return processes[:30]  # 只返回前30个进程，减少UI渲染压力
    
    def kill_process(self, pid):
        """结束进程"""
        try:
            proc = psutil.Process(pid)
            proc.terminate()
            return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return False
    
    def get_service_list(self):
        """获取服务列表"""
        services = []
        for service in psutil.win_service_iter():
            try:
                service_name = service.name()
                service_status = service.status()
                service_description = ""
                try:
                    service_description = service.description()
                except Exception:
                    service_description = "无法获取描述"
                
                services.append({
                    'name': service_name,
                    'status': service_status,
                    'description': service_description
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return services
    
    def start_service(self, service_name):
        """启动服务"""
        try:
            service = psutil.win_service_get(service_name)
            service.start()
            return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
            return False
    
    def stop_service(self, service_name):
        """停止服务"""
        try:
            service = psutil.win_service_get(service_name)
            service.stop()
            return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
            return False
    
    def get_startup_list(self):
        """获取启动项列表"""
        # 简单实现：获取开机启动的进程
        startup_programs = []
        
        if platform.system() == 'Windows':
            # 尝试从注册表获取启动项
            try:
                import winreg
                reg_path = r'SOFTWARE\Microsoft\Windows\CurrentVersion\Run'
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path) as key:
                    for i in range(winreg.QueryInfoKey(key)[1]):
                        name, value, _ = winreg.EnumValue(key, i)
                        startup_programs.append({
                            'name': name,
                            'path': value,
                            'status': '启用'
                        })
            except Exception:
                pass
        
        return startup_programs
    
    def clean_system(self):
        """系统清理（简单实现）"""
        # 实际清理功能需要更复杂的逻辑，这里只是示例
        print("开始系统清理...")
        
        # 清理临时文件
        temp_path = os.path.join(os.environ['TEMP'], '*')
        try:
            subprocess.run(['del', '/f', '/q', temp_path], shell=True, capture_output=True)
        except Exception:
            pass
        
        print("系统清理完成")
        return True
    
    def get_network_connections(self):
        """获取网络连接列表"""
        connections = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED':
                try:
                    proc_name = psutil.Process(conn.pid).name() if conn.pid else '未知'
                    local_addr = f"{conn.laddr.ip}:{conn.laddr.port}"
                    remote_addr = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else '0.0.0.0:0'
                    connections.append({
                        'local_address': local_addr,
                        'remote_address': remote_addr,
                        'status': conn.status,
                        'pid': proc_name
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        return connections
    
    def get_network_traffic(self):
        """获取网络流量"""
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