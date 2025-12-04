from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox, QLabel, QTableWidget, QTableWidgetItem, QProgressBar
from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor
from modules.system_info import SystemInfo

class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.system_info = SystemInfo()
        
        self.init_ui()
        self.update_all_data()
        
        # 设置定时器
        self.real_time_timer = QTimer()
        self.real_time_timer.timeout.connect(self.update_realtime_data)
        self.real_time_timer.start(1000)  # 每秒更新一次
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 顶部概览区域 - 关键性能指标
        overview_group = QGroupBox("系统概览")
        overview_layout = QGridLayout()
        overview_layout.setSpacing(15)
        
        # CPU指标
        cpu_layout = QVBoxLayout()
        self.cpu_label = QLabel("CPU使用率")
        self.cpu_value = QLabel("0.0%")
        self.cpu_value.setStyleSheet("font-size: 24px; font-weight: bold;")
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setRange(0, 100)
        self.cpu_bar.setValue(0)
        self.cpu_bar.setStyleSheet("QProgressBar::chunk { background-color: rgb(0, 190, 120); }")
        cpu_layout.addWidget(self.cpu_label)
        cpu_layout.addWidget(self.cpu_value)
        cpu_layout.addWidget(self.cpu_bar)
        overview_layout.addLayout(cpu_layout, 0, 0)
        
        # 内存指标
        mem_layout = QVBoxLayout()
        self.mem_label = QLabel("内存使用率")
        self.mem_value = QLabel("0.0%")
        self.mem_value.setStyleSheet("font-size: 24px; font-weight: bold;")
        self.mem_bar = QProgressBar()
        self.mem_bar.setRange(0, 100)
        self.mem_bar.setValue(0)
        self.mem_bar.setStyleSheet("QProgressBar::chunk { background-color: rgb(0, 190, 120); }")
        mem_layout.addWidget(self.mem_label)
        mem_layout.addWidget(self.mem_value)
        mem_layout.addWidget(self.mem_bar)
        overview_layout.addLayout(mem_layout, 0, 1)
        
        # 磁盘指标
        disk_layout = QVBoxLayout()
        self.disk_label = QLabel("磁盘使用率")
        self.disk_value = QLabel("0.0%")
        self.disk_value.setStyleSheet("font-size: 24px; font-weight: bold;")
        self.disk_bar = QProgressBar()
        self.disk_bar.setRange(0, 100)
        self.disk_bar.setValue(0)
        self.disk_bar.setStyleSheet("QProgressBar::chunk { background-color: rgb(0, 190, 120); }")
        disk_layout.addWidget(self.disk_label)
        disk_layout.addWidget(self.disk_value)
        disk_layout.addWidget(self.disk_bar)
        overview_layout.addLayout(disk_layout, 1, 0)
        
        # 网络指标
        net_layout = QVBoxLayout()
        self.net_label = QLabel("网络流量")
        self.upload_value = QLabel("上传: 0 KB/s")
        self.download_value = QLabel("下载: 0 KB/s")
        net_layout.addWidget(self.net_label)
        net_layout.addWidget(self.upload_value)
        net_layout.addWidget(self.download_value)
        overview_layout.addLayout(net_layout, 1, 1)
        
        overview_group.setLayout(overview_layout)
        layout.addWidget(overview_group)
        
        # 系统信息区域
        info_group = QGroupBox("系统信息")
        info_layout = QVBoxLayout()
        
        # 硬件信息表格
        self.hardware_table = QTableWidget()
        self.hardware_table.setColumnCount(2)
        self.hardware_table.setHorizontalHeaderLabels(["项目", "信息"])
        self.hardware_table.setRowCount(6)
        self.hardware_table.verticalHeader().setVisible(False)
        self.hardware_table.setAlternatingRowColors(True)
        self.hardware_table.setStyleSheet("""
            QTableWidget { font-size: 12px; }
            QTableWidget::item { padding: 6px; }
            QHeaderView::section { background-color: #f0f0f0; padding: 6px; }
        """)
        info_layout.addWidget(self.hardware_table)
        
        # 磁盘信息表格
        disk_group = QGroupBox("磁盘信息")
        disk_layout = QVBoxLayout()
        
        self.disk_table = QTableWidget()
        self.disk_table.setColumnCount(6)
        self.disk_table.setHorizontalHeaderLabels(["盘符", "文件系统", "总量(GB)", "已用(GB)", "可用(GB)", "使用率(%)"])
        self.disk_table.verticalHeader().setVisible(False)
        self.disk_table.setAlternatingRowColors(True)
        self.disk_table.setStyleSheet("""
            QTableWidget { font-size: 12px; }
            QTableWidget::item { padding: 6px; }
            QHeaderView::section { background-color: #f0f0f0; padding: 6px; }
        """)
        
        disk_layout.addWidget(self.disk_table)
        disk_group.setLayout(disk_layout)
        info_layout.addWidget(disk_group)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        self.setLayout(layout)
    
    def update_all_data(self):
        self.update_realtime_data()
        self.update_hardware_info()
    
    def update_realtime_data(self):
        try:
            # 更新CPU数据
            cpu_info = self.system_info.get_cpu_info()
            cpu_usage = cpu_info['usage']
            self.cpu_value.setText(f"{cpu_usage:.1f}%")
            self.cpu_bar.setValue(int(cpu_usage))
            self.cpu_bar.setStyleSheet(f"QProgressBar::chunk {{ background-color: {self._get_color_by_value(cpu_usage)}; }}")
            
            # 更新内存数据
            mem_info = self.system_info.get_memory_info()
            mem_usage = mem_info['usage']
            self.mem_value.setText(f"{mem_usage:.1f}%")
            self.mem_bar.setValue(int(mem_usage))
            self.mem_bar.setStyleSheet(f"QProgressBar::chunk {{ background-color: {self._get_color_by_value(mem_usage)}; }}")
            
            # 更新网络数据
            try:
                traffic = self.system_info.get_network_traffic()
                self.upload_value.setText(f"上传: {traffic['upload']} KB/s")
                self.download_value.setText(f"下载: {traffic['download']} KB/s")
            except Exception:
                self.upload_value.setText("上传: 0 KB/s")
                self.download_value.setText("下载: 0 KB/s")
            
            # 更新所有磁盘信息
            self.update_all_disk_info()
        except Exception:
            pass
    
    def update_all_disk_info(self):
        """更新所有磁盘信息"""
        try:
            all_disk_info = self.system_info.get_all_disk_info()
            
            # 更新磁盘表格
            self.disk_table.setRowCount(len(all_disk_info))
            
            for i, disk_info in enumerate(all_disk_info):
                # 更新每行数据
                self.disk_table.setItem(i, 0, QTableWidgetItem(disk_info['mountpoint']))
                self.disk_table.setItem(i, 1, QTableWidgetItem(disk_info['fstype']))
                self.disk_table.setItem(i, 2, QTableWidgetItem(f"{disk_info['total']:.2f}"))
                self.disk_table.setItem(i, 3, QTableWidgetItem(f"{disk_info['used']:.2f}"))
                self.disk_table.setItem(i, 4, QTableWidgetItem(f"{disk_info['free']:.2f}"))
                
                # 设置使用率单元格和进度条
                usage_item = QTableWidgetItem(f"{disk_info['usage']:.1f}%")
                
                # 根据使用率设置颜色
                if disk_info['usage'] < 50:
                    usage_item.setForeground(QColor(0, 190, 120))
                elif disk_info['usage'] < 80:
                    usage_item.setForeground(QColor(240, 170, 50))
                else:
                    usage_item.setForeground(QColor(230, 70, 80))
                
                self.disk_table.setItem(i, 5, usage_item)
            
            # 调整列宽
            self.disk_table.resizeColumnsToContents()
            
            # 如果有磁盘信息，更新概览区域的磁盘使用率
            if all_disk_info:
                # 使用第一个磁盘的信息作为概览
                first_disk = all_disk_info[0]
                self.disk_value.setText(f"{first_disk['usage']:.1f}%")
                self.disk_bar.setValue(int(first_disk['usage']))
                self.disk_bar.setStyleSheet(f"QProgressBar::chunk {{ background-color: {self._get_color_by_value(first_disk['usage'])}; }}")
        except Exception:
            pass
    
    def update_hardware_info(self):
        try:
            # 获取硬件信息
            cpu_info = self.system_info.get_cpu_info()
            mem_info = self.system_info.get_memory_info()
            disk_info = self.system_info.get_disk_info()
            gpu_info = self.system_info.get_gpu_info()
            uptime = self.system_info.get_uptime()
            
            # 更新硬件信息表格
            hardware_data = [
                ["操作系统", "Windows 10/11"],
                ["CPU型号", cpu_info['name']],
                ["内存总量", f"{mem_info['total']} GB"],
                ["显卡信息", gpu_info['name']],
                ["磁盘总量", f"{disk_info['total']} GB"],
                ["运行时间", uptime]
            ]
            
            for i, (item, value) in enumerate(hardware_data):
                self.hardware_table.setItem(i, 0, QTableWidgetItem(item))
                self.hardware_table.setItem(i, 1, QTableWidgetItem(value))
                
            # 调整表格列宽
            self.hardware_table.resizeColumnsToContents()
        except Exception:
            pass
    
    def _get_color_by_value(self, value):
        """根据值返回对应的颜色"""
        if value < 50:
            return "rgb(0, 190, 120)"  # 绿色
        elif value < 80:
            return "rgb(240, 170, 50)"  # 黄色
        else:
            return "rgb(230, 70, 80)"  # 红色
