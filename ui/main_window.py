from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QStackedLayout
from PySide6.QtGui import QIcon
from ui.dashboard_page import DashboardPage
from ui.process_page import ProcessPage
from ui.app_page import AppPage
from ui.registry_page import RegistryPage
from ui.settings_page import SettingsPage
from ui.dev_env_page import DevEnvPage
from ui.package_manager_page import PackageManagerPage

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("玩机管家")
        self.setGeometry(100, 100, 1200, 800)
        
        # 设置应用样式
        self.setStyleSheet("""
            QWidget {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                font-size: 10pt;
                color: #333333;
                background-color: #ffffff;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #cccccc;
                border-radius: 4px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #106ebe;
            }
            QPushButton:pressed {
                background-color: #005a9e;
            }
            QPushButton:checked {
                background-color: #005a9e;
            }
            QLineEdit {
                border: 1px solid #cccccc;
                border-radius: 3px;
                padding: 5px;
            }
            QLineEdit:focus {
                border-color: #0078d4;
            }
            QTableWidget {
                gridline-color: #cccccc;
            }
            QHeaderView::section {
                background-color: #f0f0f0;
                padding: 5px;
                border: 1px solid #cccccc;
            }
            QTreeWidget {
                gridline-color: #cccccc;
            }
        """)
        
        # 创建主布局
        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        self.setCentralWidget(main_widget)
        
        # 创建侧边导航栏
        self.nav_widget = QWidget()
        self.nav_widget.setFixedWidth(200)
        nav_layout = QVBoxLayout(self.nav_widget)
        
        # 创建导航按钮
        self.dashboard_btn = QPushButton("仪表盘")
        self.dashboard_btn.setCheckable(True)
        self.dashboard_btn.setChecked(True)
        self.dashboard_btn.clicked.connect(lambda: self.switch_page(0))
        
        self.process_btn = QPushButton("进程管理")
        self.process_btn.setCheckable(True)
        self.process_btn.clicked.connect(lambda: self.switch_page(1))
        
        self.app_btn = QPushButton("应用管理")
        self.app_btn.setCheckable(True)
        self.app_btn.clicked.connect(lambda: self.switch_page(2))
        
        self.registry_btn = QPushButton("注册表管理")
        self.registry_btn.setCheckable(True)
        self.registry_btn.clicked.connect(lambda: self.switch_page(3))
        
        self.settings_btn = QPushButton("设置")
        self.settings_btn.setCheckable(True)
        self.settings_btn.clicked.connect(lambda: self.switch_page(6))
        
        self.dev_env_btn = QPushButton("开发环境")
        self.dev_env_btn.setCheckable(True)
        self.dev_env_btn.clicked.connect(lambda: self.switch_page(4))
        
        self.package_btn = QPushButton("包管理")
        self.package_btn.setCheckable(True)
        self.package_btn.clicked.connect(lambda: self.switch_page(5))
        
        # 添加导航按钮到布局
        nav_layout.addWidget(self.dashboard_btn)
        nav_layout.addWidget(self.process_btn)
        nav_layout.addWidget(self.app_btn)
        nav_layout.addWidget(self.registry_btn)
        nav_layout.addWidget(self.dev_env_btn)
        nav_layout.addWidget(self.package_btn)
        nav_layout.addWidget(self.settings_btn)
        nav_layout.addStretch()
        
        # 创建页面堆叠布局
        self.stacked_layout = QStackedLayout()
        
        # 创建各个页面
        self.dashboard_page = DashboardPage()
        self.process_page = ProcessPage()
        self.app_page = AppPage()
        self.registry_page = RegistryPage()
        self.dev_env_page = DevEnvPage()
        self.package_page = PackageManagerPage()
        self.settings_page = SettingsPage()
        
        # 添加页面到堆叠布局
        self.stacked_layout.addWidget(self.dashboard_page)
        self.stacked_layout.addWidget(self.process_page)
        self.stacked_layout.addWidget(self.app_page)
        self.stacked_layout.addWidget(self.registry_page)
        self.stacked_layout.addWidget(self.dev_env_page)
        self.stacked_layout.addWidget(self.package_page)
        self.stacked_layout.addWidget(self.settings_page)
        
        # 添加导航栏和页面到主布局
        main_layout.addWidget(self.nav_widget)
        main_layout.addLayout(self.stacked_layout, 1)
    
    def switch_page(self, index):
        # 切换页面
        self.stacked_layout.setCurrentIndex(index)
        
        # 更新按钮状态
        self.dashboard_btn.setChecked(index == 0)
        self.process_btn.setChecked(index == 1)
        self.app_btn.setChecked(index == 2)
        self.registry_btn.setChecked(index == 3)
        self.dev_env_btn.setChecked(index == 4)
        self.package_btn.setChecked(index == 5)
        self.settings_btn.setChecked(index == 6)
        
    def resizeEvent(self, event):
        # 窗口大小变化时，触发各个页面的调整
        super().resizeEvent(event)
        # 可以在这里添加具体的调整逻辑，确保响应式设计