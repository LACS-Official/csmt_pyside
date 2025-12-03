from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QProgressBar, QTableWidget, QTableWidgetItem, QGridLayout
from PySide6.QtCore import QTimer
from modules.system_info import SystemInfo

class SystemInfoUI(QWidget):
    def __init__(self):
        super().__init__()
        self.system_info = SystemInfo()
        self.init_ui()
        self.update_system_info()
        
        # 设置定时器，每2秒更新一次系统状态，减少资源占用
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_system_info)
        self.timer.start(2000)
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 硬件信息区域
        hardware_group = QGroupBox("硬件信息")
        hardware_layout = QGridLayout()
        
        # CPU信息
        self.cpu_label = QLabel("CPU: ")
        self.cpu_usage = QProgressBar()
        self.cpu_usage.setMaximum(100)
        hardware_layout.addWidget(self.cpu_label, 0, 0)
        hardware_layout.addWidget(self.cpu_usage, 0, 1)
        
        # 内存信息
        self.mem_label = QLabel("内存: ")
        self.mem_usage = QProgressBar()
        self.mem_usage.setMaximum(100)
        hardware_layout.addWidget(self.mem_label, 1, 0)
        hardware_layout.addWidget(self.mem_usage, 1, 1)
        
        # 存储信息
        self.disk_label = QLabel("存储: ")
        self.disk_usage = QProgressBar()
        self.disk_usage.setMaximum(100)
        hardware_layout.addWidget(self.disk_label, 2, 0)
        hardware_layout.addWidget(self.disk_usage, 2, 1)
        
        # 显卡信息
        self.gpu_label = QLabel("显卡: ")
        hardware_layout.addWidget(self.gpu_label, 3, 0, 1, 2)
        
        hardware_group.setLayout(hardware_layout)
        layout.addWidget(hardware_group)
        
        # 系统状态区域
        status_group = QGroupBox("系统状态")
        status_layout = QVBoxLayout()
        
        # 运行时间
        self.uptime_label = QLabel("运行时间: ")
        status_layout.addWidget(self.uptime_label)
        
        # 进程列表
        self.process_table = QTableWidget()
        self.process_table.setColumnCount(4)
        self.process_table.setHorizontalHeaderLabels(["进程名", "PID", "CPU占用(%)", "内存占用(MB)"])
        status_layout.addWidget(self.process_table)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        self.setLayout(layout)
    
    def update_system_info(self):
        try:
            # 更新硬件信息
            cpu_info = self.system_info.get_cpu_info()
            self.cpu_label.setText(f"CPU: {cpu_info['name']}")
            self.cpu_usage.setValue(cpu_info['usage'])
        except Exception:
            self.cpu_label.setText("CPU: 无法获取信息")
            self.cpu_usage.setValue(0)
        
        try:
            mem_info = self.system_info.get_memory_info()
            self.mem_label.setText(f"内存: {mem_info['used']} GB / {mem_info['total']} GB")
            self.mem_usage.setValue(mem_info['usage'])
        except Exception:
            self.mem_label.setText("内存: 无法获取信息")
            self.mem_usage.setValue(0)
        
        try:
            disk_info = self.system_info.get_disk_info()
            self.disk_label.setText(f"存储: {disk_info['used']} GB / {disk_info['total']} GB")
            self.disk_usage.setValue(disk_info['usage'])
        except Exception:
            self.disk_label.setText("存储: 无法获取信息")
            self.disk_usage.setValue(0)
        
        try:
            gpu_info = self.system_info.get_gpu_info()
            self.gpu_label.setText(f"显卡: {gpu_info['name']}")
        except Exception:
            self.gpu_label.setText("显卡: 无法获取信息")
        
        try:
            # 更新系统状态
            uptime = self.system_info.get_uptime()
            self.uptime_label.setText(f"运行时间: {uptime}")
        except Exception:
            self.uptime_label.setText("运行时间: 无法获取信息")
        
        try:
            # 更新进程列表
            processes = self.system_info.get_process_list()
            self.process_table.setRowCount(len(processes))
            for i, proc in enumerate(processes):
                self.process_table.setItem(i, 0, QTableWidgetItem(proc['name']))
                self.process_table.setItem(i, 1, QTableWidgetItem(str(proc['pid'])))
                self.process_table.setItem(i, 2, QTableWidgetItem(str(proc['cpu_usage'])))
                self.process_table.setItem(i, 3, QTableWidgetItem(str(proc['memory_usage'])))
        except Exception:
            self.process_table.setRowCount(0)