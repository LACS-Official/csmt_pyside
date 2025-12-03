from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QLineEdit, QComboBox, QSpinBox, QFormLayout, QAbstractItemView
from PySide6.QtCore import QTimer
from modules.system_manager import SystemManager

class ProcessPage(QWidget):
    def __init__(self):
        super().__init__()
        self.system_manager = SystemManager()
        self.process_list = []
        self.init_ui()
        self.load_processes()
        
        # 设置定时器，每秒更新一次进程列表
        self.timer = QTimer()
        self.timer.timeout.connect(self.load_processes)
        self.timer.start(1000)
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 搜索和筛选区域
        filter_group = QGroupBox("搜索和筛选")
        filter_layout = QHBoxLayout()
        
        # 搜索框
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索进程名称...")
        self.search_edit.textChanged.connect(self.load_processes)
        filter_layout.addWidget(self.search_edit)
        
        # CPU使用率筛选
        self.cpu_filter = QComboBox()
        self.cpu_filter.addItems(["所有CPU使用率", "< 5%", "5-20%", "> 20%"])
        self.cpu_filter.currentTextChanged.connect(self.load_processes)
        filter_layout.addWidget(self.cpu_filter)
        
        # 内存使用率筛选
        self.mem_filter = QComboBox()
        self.mem_filter.addItems(["所有内存使用率", "< 100MB", "100MB-500MB", "> 500MB"])
        self.mem_filter.currentTextChanged.connect(self.load_processes)
        filter_layout.addWidget(self.mem_filter)
        
        filter_group.setLayout(filter_layout)
        layout.addWidget(filter_group)
        
        # 进程列表区域
        process_group = QGroupBox("进程列表")
        process_layout = QVBoxLayout()
        
        # 进程表格
        self.process_table = QTableWidget()
        self.process_table.setColumnCount(5)
        self.process_table.setHorizontalHeaderLabels(["进程名", "PID", "CPU占用(%)", "内存占用(MB)", "启动时间"])
        self.process_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        # 允许按列排序
        self.process_table.setSortingEnabled(True)
        process_layout.addWidget(self.process_table)
        
        # 进程操作按钮
        button_layout = QHBoxLayout()
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.clicked.connect(self.load_processes)
        button_layout.addWidget(self.refresh_btn)
        
        self.kill_btn = QPushButton("结束进程")
        self.kill_btn.clicked.connect(self.kill_process)
        button_layout.addWidget(self.kill_btn)
        
        button_layout.addStretch()
        process_layout.addLayout(button_layout)
        
        process_group.setLayout(process_layout)
        layout.addWidget(process_group)
        
        # 进程统计信息
        stats_group = QGroupBox("进程统计")
        stats_layout = QHBoxLayout()
        
        self.total_processes_label = QLabel("总进程数: 0")
        stats_layout.addWidget(self.total_processes_label)
        
        self.cpu_total_label = QLabel("总CPU占用: 0%")
        stats_layout.addWidget(self.cpu_total_label)
        
        self.mem_total_label = QLabel("总内存占用: 0 MB")
        stats_layout.addWidget(self.mem_total_label)
        
        stats_layout.addStretch()
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        self.setLayout(layout)
    
    def load_processes(self):
        """加载进程列表"""
        try:
            # 获取进程列表
            processes = self.system_manager.get_process_list()
            
            # 应用搜索和筛选
            filtered_processes = self._filter_processes(processes)
            
            # 更新进程列表
            self.process_table.setRowCount(len(filtered_processes))
            
            total_cpu = 0
            total_mem = 0
            
            for i, proc in enumerate(filtered_processes):
                # 添加进程信息到表格
                self.process_table.setItem(i, 0, QTableWidgetItem(proc['name']))
                self.process_table.setItem(i, 1, QTableWidgetItem(str(proc['pid'])))
                
                # CPU占用率
                cpu_item = QTableWidgetItem(f"{proc['cpu_usage']:.1f}")
                cpu_item.setTextAlignment(132)  # 居中对齐
                self.process_table.setItem(i, 2, cpu_item)
                
                # 内存占用
                mem_item = QTableWidgetItem(f"{proc['memory_usage']:.1f}")
                mem_item.setTextAlignment(132)
                self.process_table.setItem(i, 3, mem_item)
                
                # 启动时间（简化处理，实际需要获取）
                self.process_table.setItem(i, 4, QTableWidgetItem("未知"))
                
                # 累计统计
                total_cpu += proc['cpu_usage']
                total_mem += proc['memory_usage']
            
            # 更新统计信息
            self.total_processes_label.setText(f"总进程数: {len(filtered_processes)}")
            self.cpu_total_label.setText(f"总CPU占用: {total_cpu:.1f}%")
            self.mem_total_label.setText(f"总内存占用: {total_mem:.1f} MB")
        except Exception as e:
            pass
    
    def _filter_processes(self, processes):
        """筛选进程"""
        search_text = self.search_edit.text().lower()
        cpu_filter = self.cpu_filter.currentText()
        mem_filter = self.mem_filter.currentText()
        
        filtered = []
        for proc in processes:
            # 搜索筛选
            if search_text and search_text not in proc['name'].lower():
                continue
            
            # CPU使用率筛选
            if cpu_filter == "< 5%" and proc['cpu_usage'] >= 5:
                continue
            elif cpu_filter == "5-20%" and not (5 <= proc['cpu_usage'] <= 20):
                continue
            elif cpu_filter == "> 20%" and proc['cpu_usage'] <= 20:
                continue
            
            # 内存使用率筛选
            if mem_filter == "< 100MB" and proc['memory_usage'] >= 100:
                continue
            elif mem_filter == "100MB-500MB" and not (100 <= proc['memory_usage'] <= 500):
                continue
            elif mem_filter == "> 500MB" and proc['memory_usage'] <= 500:
                continue
            
            filtered.append(proc)
        
        return filtered
    
    def kill_process(self):
        """结束选中的进程"""
        try:
            selected_rows = self.process_table.selectionModel().selectedRows()
            if not selected_rows:
                return
            
            for index in selected_rows:
                pid = int(self.process_table.item(index.row(), 1).text())
                self.system_manager.kill_process(pid)
            
            # 刷新进程列表
            self.load_processes()
        except Exception as e:
            pass
