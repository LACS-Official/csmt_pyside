from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QGridLayout, QDialog, QFormLayout, QLineEdit, QTextEdit, QAbstractItemView
from modules.app_manager import AppManager

class AppManagerUI(QWidget):
    def __init__(self):
        super().__init__()
        self.app_manager = AppManager()
        self.init_ui()
        self.load_installed_apps()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 应用列表区域
        app_list_group = QGroupBox("已安装应用")
        app_list_layout = QVBoxLayout()
        
        # 应用列表表格
        self.app_table = QTableWidget()
        self.app_table.setColumnCount(3)
        self.app_table.setHorizontalHeaderLabels(["应用名", "版本", "发布者"])
        self.app_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        app_list_layout.addWidget(self.app_table)
        
        # 应用操作按钮
        button_layout = QHBoxLayout()
        
        self.detail_btn = QPushButton("查看详情")
        self.detail_btn.clicked.connect(self.show_app_detail)
        button_layout.addWidget(self.detail_btn)
        
        self.launch_btn = QPushButton("启动应用")
        self.launch_btn.clicked.connect(self.launch_app)
        button_layout.addWidget(self.launch_btn)
        
        self.uninstall_btn = QPushButton("卸载应用")
        self.uninstall_btn.clicked.connect(self.uninstall_app)
        button_layout.addWidget(self.uninstall_btn)
        
        self.backup_btn = QPushButton("备份应用")
        self.backup_btn.clicked.connect(self.backup_app)
        button_layout.addWidget(self.backup_btn)
        
        self.update_btn = QPushButton("检查更新")
        self.update_btn.clicked.connect(self.check_update)
        button_layout.addWidget(self.update_btn)
        
        app_list_layout.addLayout(button_layout)
        app_list_group.setLayout(app_list_layout)
        layout.addWidget(app_list_group)
        
        self.setLayout(layout)
    
    def load_installed_apps(self):
        try:
            apps = self.app_manager.get_installed_apps()
            self.app_table.setRowCount(len(apps))
            for i, app in enumerate(apps):
                self.app_table.setItem(i, 0, QTableWidgetItem(app['name']))
                self.app_table.setItem(i, 1, QTableWidgetItem(app['version'] if app['version'] else "未知"))
                self.app_table.setItem(i, 2, QTableWidgetItem(app['publisher'] if app['publisher'] else "未知"))
        except Exception:
            self.app_table.setRowCount(0)
    
    def show_app_detail(self):
        try:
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
                    layout.addRow("卸载命令:", QTextEdit(app['uninstall_string'] if app['uninstall_string'] else "未知"))
                    
                    dialog.setLayout(layout)
                    dialog.exec()
        except Exception:
            pass
    
    def launch_app(self):
        try:
            selected_row = self.app_table.currentRow()
            if selected_row >= 0:
                app_name = self.app_table.item(selected_row, 0).text()
                self.app_manager.launch_app(app_name)
        except Exception:
            pass
    
    def uninstall_app(self):
        try:
            selected_row = self.app_table.currentRow()
            if selected_row >= 0:
                app_name = self.app_table.item(selected_row, 0).text()
                self.app_manager.uninstall_app(app_name)
        except Exception:
            pass
    
    def backup_app(self):
        try:
            selected_row = self.app_table.currentRow()
            if selected_row >= 0:
                app_name = self.app_table.item(selected_row, 0).text()
                self.app_manager.backup_app(app_name)
        except Exception:
            pass
    
    def check_update(self):
        try:
            selected_row = self.app_table.currentRow()
            if selected_row >= 0:
                app_name = self.app_table.item(selected_row, 0).text()
                self.app_manager.check_update(app_name)
        except Exception:
            pass