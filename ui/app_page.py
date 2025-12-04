from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QLineEdit, QComboBox, QDialog, QFormLayout, QAbstractItemView, QProgressBar, QStatusBar
from PySide6.QtCore import Qt
from PySide6.QtCore import QTimer
from modules.app_manager import AppManager

class AppPage(QWidget):
    def __init__(self):
        super().__init__()
        self.app_manager = AppManager()
        self.init_ui()
        self.load_apps()
        
        # 设置定时器，每分钟更新一次应用列表
        self.timer = QTimer()
        self.timer.timeout.connect(self.load_apps)
        self.timer.start(60000)
    
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 搜索和筛选区域
        filter_group = QGroupBox("搜索和筛选")
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)
        
        # 搜索框
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索应用名称...")
        self.search_edit.textChanged.connect(self.load_apps)
        filter_layout.addWidget(self.search_edit)
        
        filter_group.setLayout(filter_layout)
        layout.addWidget(filter_group)
        
        # 应用列表区域
        app_list_group = QGroupBox("已安装应用")
        app_list_layout = QVBoxLayout()
        
        # 应用表格
        self.app_table = QTableWidget()
        self.app_table.setColumnCount(4)
        self.app_table.setHorizontalHeaderLabels(["应用名", "版本", "发布者", "安装路径"])
        self.app_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        # 允许按列排序
        self.app_table.setSortingEnabled(True)
        # 启用交替行颜色
        self.app_table.setAlternatingRowColors(True)
        app_list_layout.addWidget(self.app_table)
        
        # 加载进度条
        self.loading_bar = QProgressBar()
        self.loading_bar.setVisible(False)
        self.loading_bar.setAlignment(Qt.AlignCenter)
        app_list_layout.addWidget(self.loading_bar)
        
        # 应用操作按钮
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.clicked.connect(self.load_apps)
        button_layout.addWidget(self.refresh_btn)
        
        self.detail_btn = QPushButton("查看详情")
        self.detail_btn.clicked.connect(self.show_app_detail)
        button_layout.addWidget(self.detail_btn)
        
        self.launch_btn = QPushButton("启动应用")
        self.launch_btn.clicked.connect(self.launch_app)
        # 设置启动按钮样式
        self.launch_btn.setStyleSheet("background-color: #27ae60; color: white; border-radius: 6px; padding: 10px 20px;")
        button_layout.addWidget(self.launch_btn)
        
        self.uninstall_btn = QPushButton("卸载应用")
        self.uninstall_btn.clicked.connect(self.uninstall_app)
        # 设置危险操作按钮样式
        self.uninstall_btn.setStyleSheet("background-color: #e74c3c; color: white; border-radius: 6px; padding: 10px 20px;")
        button_layout.addWidget(self.uninstall_btn)
        
        button_layout.addStretch()
        app_list_layout.addLayout(button_layout)
        
        app_list_group.setLayout(app_list_layout)
        layout.addWidget(app_list_group)
        
        # 状态栏
        self.status_bar = QStatusBar()
        layout.addWidget(self.status_bar)
        
        self.setLayout(layout)
    
    def load_apps(self):
        """加载应用列表"""
        # 显示加载状态
        self.loading_bar.setVisible(True)
        self.status_bar.showMessage("正在加载应用列表...")
        
        try:
            search_text = self.search_edit.text()
            apps = self.app_manager.get_installed_apps()
            
            # 应用搜索
            if search_text:
                apps = self.app_manager.search_apps(search_text)
            
            # 更新表格
            self.app_table.setRowCount(len(apps))
            for i, app in enumerate(apps):
                self.app_table.setItem(i, 0, QTableWidgetItem(app['name']))
                self.app_table.setItem(i, 1, QTableWidgetItem(app['version']))
                self.app_table.setItem(i, 2, QTableWidgetItem(app['publisher']))
                self.app_table.setItem(i, 3, QTableWidgetItem(app['install_location'] if app['install_location'] else "未知"))
            
            # 更新状态
            self.status_bar.showMessage(f"共找到 {len(apps)} 个应用")
        except Exception as e:
            # 显示错误信息
            self.status_bar.showMessage(f"加载应用列表失败: {str(e)}")
            self.app_table.setRowCount(0)
        finally:
            # 隐藏加载状态
            self.loading_bar.setVisible(False)
    
    def show_app_detail(self):
        """查看应用详情"""
        selected_row = self.app_table.currentRow()
        if selected_row >= 0:
            app_name = self.app_table.item(selected_row, 0).text()
            app = self.app_manager.get_app_detail(app_name)
            if app:
                dialog = QDialog(self)
                dialog.setWindowTitle("应用详情")
                layout = QFormLayout()
                
                layout.addRow("应用名:", QLabel(app['name']))
                layout.addRow("版本:", QLabel(app['version'] if app['version'] else "未知"))
                layout.addRow("发布者:", QLabel(app['publisher'] if app['publisher'] else "未知"))
                layout.addRow("安装路径:", QLabel(app['install_location'] if app['install_location'] else "未知"))
                layout.addRow("卸载命令:", QLabel(app['uninstall_string'] if app['uninstall_string'] else "未知"))
                
                dialog.setLayout(layout)
                dialog.exec()
    
    def launch_app(self):
        """启动应用"""
        selected_row = self.app_table.currentRow()
        if selected_row >= 0:
            app_name = self.app_table.item(selected_row, 0).text()
            self.app_manager.launch_app(app_name)
    
    def uninstall_app(self):
        """卸载应用"""
        selected_row = self.app_table.currentRow()
        if selected_row >= 0:
            app_name = self.app_table.item(selected_row, 0).text()
            self.app_manager.uninstall_app(app_name)