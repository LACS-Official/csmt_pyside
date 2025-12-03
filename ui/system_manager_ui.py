from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QGridLayout, QTabWidget, QProgressBar, QAbstractItemView
from modules.system_manager import SystemManager
from PySide6.QtCore import QTimer

class SystemManagerUI(QWidget):
    def __init__(self):
        super().__init__()
        self.system_manager = SystemManager()
        self.init_ui()
        self.update_process_list()
        self.update_service_list()
        self.update_startup_list()
        
        # 设置定时器，每2秒更新一次进程和网络信息，减少资源占用
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_realtime_info)
        self.timer.start(2000)
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 创建标签页控件
        self.tabs = QTabWidget()
        
        # 进程管理标签页
        self.process_tab = QWidget()
        self.init_process_tab()
        self.tabs.addTab(self.process_tab, "进程管理")
        
        # 服务控制标签页
        self.service_tab = QWidget()
        self.init_service_tab()
        self.tabs.addTab(self.service_tab, "服务控制")
        
        # 启动项管理标签页
        self.startup_tab = QWidget()
        self.init_startup_tab()
        self.tabs.addTab(self.startup_tab, "启动项管理")
        
        # 系统清理标签页
        self.clean_tab = QWidget()
        self.init_clean_tab()
        self.tabs.addTab(self.clean_tab, "系统清理")
        
        # 网络监控标签页
        self.network_tab = QWidget()
        self.init_network_tab()
        self.tabs.addTab(self.network_tab, "网络监控")
        
        layout.addWidget(self.tabs)
        self.setLayout(layout)
    
    def init_process_tab(self):
        layout = QVBoxLayout()
        
        # 进程列表
        self.process_table = QTableWidget()
        self.process_table.setColumnCount(4)
        self.process_table.setHorizontalHeaderLabels(["进程名", "PID", "CPU占用(%)", "内存占用(MB)"])
        self.process_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.process_table)
        
        # 进程操作按钮
        button_layout = QHBoxLayout()
        
        self.kill_btn = QPushButton("结束进程")
        self.kill_btn.clicked.connect(self.kill_process)
        button_layout.addWidget(self.kill_btn)
        
        self.refresh_process_btn = QPushButton("刷新")
        self.refresh_process_btn.clicked.connect(self.update_process_list)
        button_layout.addWidget(self.refresh_process_btn)
        
        layout.addLayout(button_layout)
        self.process_tab.setLayout(layout)
    
    def init_service_tab(self):
        layout = QVBoxLayout()
        
        # 服务列表
        self.service_table = QTableWidget()
        self.service_table.setColumnCount(3)
        self.service_table.setHorizontalHeaderLabels(["服务名", "状态", "描述"])
        self.service_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.service_table)
        
        # 服务操作按钮
        button_layout = QHBoxLayout()
        
        self.start_service_btn = QPushButton("启动服务")
        self.start_service_btn.clicked.connect(self.start_service)
        button_layout.addWidget(self.start_service_btn)
        
        self.stop_service_btn = QPushButton("停止服务")
        self.stop_service_btn.clicked.connect(self.stop_service)
        button_layout.addWidget(self.stop_service_btn)
        
        self.refresh_service_btn = QPushButton("刷新")
        self.refresh_service_btn.clicked.connect(self.update_service_list)
        button_layout.addWidget(self.refresh_service_btn)
        
        layout.addLayout(button_layout)
        self.service_tab.setLayout(layout)
    
    def init_startup_tab(self):
        layout = QVBoxLayout()
        
        # 启动项列表
        self.startup_table = QTableWidget()
        self.startup_table.setColumnCount(3)
        self.startup_table.setHorizontalHeaderLabels(["应用名", "路径", "状态"])
        layout.addWidget(self.startup_table)
        
        # 启动项操作按钮
        button_layout = QHBoxLayout()
        
        self.refresh_startup_btn = QPushButton("刷新")
        self.refresh_startup_btn.clicked.connect(self.update_startup_list)
        button_layout.addWidget(self.refresh_startup_btn)
        
        layout.addLayout(button_layout)
        self.startup_tab.setLayout(layout)
    
    def init_clean_tab(self):
        layout = QVBoxLayout()
        
        # 清理项列表
        self.clean_list = QTableWidget()
        self.clean_list.setColumnCount(2)
        self.clean_list.setHorizontalHeaderLabels(["清理项", "大小"])
        layout.addWidget(self.clean_list)
        
        # 清理按钮
        self.clean_btn = QPushButton("开始清理")
        self.clean_btn.clicked.connect(self.start_clean)
        layout.addWidget(self.clean_btn)
        
        # 清理进度
        self.clean_progress = QProgressBar()
        layout.addWidget(self.clean_progress)
        
        self.clean_tab.setLayout(layout)
    
    def init_network_tab(self):
        layout = QVBoxLayout()
        
        # 网络连接列表
        self.network_table = QTableWidget()
        self.network_table.setColumnCount(4)
        self.network_table.setHorizontalHeaderLabels(["本地地址", "远程地址", "状态", "进程名"])
        layout.addWidget(self.network_table)
        
        # 网络流量
        self.network_label = QLabel("网络流量: ")
        layout.addWidget(self.network_label)
        
        self.network_tab.setLayout(layout)
    
    def update_process_list(self):
        try:
            processes = self.system_manager.get_process_list()
            self.process_table.setRowCount(len(processes))
            for i, proc in enumerate(processes):
                self.process_table.setItem(i, 0, QTableWidgetItem(proc['name']))
                self.process_table.setItem(i, 1, QTableWidgetItem(str(proc['pid'])))
                self.process_table.setItem(i, 2, QTableWidgetItem(str(proc['cpu_usage'])))
                self.process_table.setItem(i, 3, QTableWidgetItem(str(proc['memory_usage'])))
        except Exception:
            self.process_table.setRowCount(0)
    
    def update_service_list(self):
        try:
            services = self.system_manager.get_service_list()
            self.service_table.setRowCount(len(services))
            for i, service in enumerate(services):
                self.service_table.setItem(i, 0, QTableWidgetItem(service['name']))
                self.service_table.setItem(i, 1, QTableWidgetItem(service['status']))
                self.service_table.setItem(i, 2, QTableWidgetItem(service['description']))
        except Exception:
            self.service_table.setRowCount(0)
    
    def update_startup_list(self):
        try:
            startups = self.system_manager.get_startup_list()
            self.startup_table.setRowCount(len(startups))
            for i, startup in enumerate(startups):
                self.startup_table.setItem(i, 0, QTableWidgetItem(startup['name']))
                self.startup_table.setItem(i, 1, QTableWidgetItem(startup['path']))
                self.startup_table.setItem(i, 2, QTableWidgetItem(startup['status']))
        except Exception:
            self.startup_table.setRowCount(0)
    
    def update_realtime_info(self):
        try:
            self.update_process_list()
            self.update_network_info()
        except Exception:
            pass
    
    def update_network_info(self):
        try:
            connections = self.system_manager.get_network_connections()
            self.network_table.setRowCount(len(connections))
            for i, conn in enumerate(connections):
                self.network_table.setItem(i, 0, QTableWidgetItem(conn['local_address']))
                self.network_table.setItem(i, 1, QTableWidgetItem(conn['remote_address']))
                self.network_table.setItem(i, 2, QTableWidgetItem(conn['status']))
                self.network_table.setItem(i, 3, QTableWidgetItem(conn['pid']))
        except Exception:
            self.network_table.setRowCount(0)
        
        try:
            traffic = self.system_manager.get_network_traffic()
            self.network_label.setText(f"网络流量: 上传 {traffic['upload']} KB/s, 下载 {traffic['download']} KB/s")
        except Exception:
            self.network_label.setText("网络流量: 无法获取信息")
    
    def kill_process(self):
        try:
            selected_row = self.process_table.currentRow()
            if selected_row >= 0:
                pid = int(self.process_table.item(selected_row, 1).text())
                self.system_manager.kill_process(pid)
                self.update_process_list()
        except Exception:
            pass
    
    def start_service(self):
        try:
            selected_row = self.service_table.currentRow()
            if selected_row >= 0:
                service_name = self.service_table.item(selected_row, 0).text()
                self.system_manager.start_service(service_name)
                self.update_service_list()
        except Exception:
            pass
    
    def stop_service(self):
        try:
            selected_row = self.service_table.currentRow()
            if selected_row >= 0:
                service_name = self.service_table.item(selected_row, 0).text()
                self.system_manager.stop_service(service_name)
                self.update_service_list()
        except Exception:
            pass
    
    def start_clean(self):
        try:
            # 简单实现，实际功能需要更复杂的清理逻辑
            self.clean_progress.setValue(50)
            self.system_manager.clean_system()
            self.clean_progress.setValue(100)
        except Exception:
            self.clean_progress.setValue(0)