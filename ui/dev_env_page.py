from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QComboBox, QGridLayout, QProgressBar, QAbstractItemView
from PySide6.QtCore import Qt, QTimer
from modules.dev_env_detector import DevEnvDetector
from utils.chart_utils import ChartUtils

class DevEnvPage(QWidget):
    def __init__(self):
        super().__init__()
        self.dev_env_detector = DevEnvDetector()
        self.detected_environments = []
        self.init_ui()
        self.load_environments()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(10, 10, 10, 10)

        # 概览区域
        overview_group = QGroupBox("开发环境概览")
        overview_layout = QGridLayout()

        # 总体统计
        self.total_label = QLabel("总数: 0")
        self.installed_label = QLabel("已安装: 0")
        self.not_installed_label = QLabel("未安装: 0")

        overview_layout.addWidget(self.total_label, 0, 0)
        overview_layout.addWidget(self.installed_label, 0, 1)
        overview_layout.addWidget(self.not_installed_label, 0, 2)

        # 安装进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        overview_layout.addWidget(self.progress_bar, 1, 0, 1, 3)

        overview_group.setLayout(overview_layout)
        layout.addWidget(overview_group)

        # 筛选和检测区域
        control_group = QGroupBox("控制选项")
        control_layout = QHBoxLayout()

        # 类型筛选
        self.type_combo = QComboBox()
        self.type_combo.addItems(["全部", "interpreter", "compiler", "package_manager", "build_system", "tool"])
        self.type_combo.currentTextChanged.connect(self.filter_environments)
        control_layout.addWidget(QLabel("类型筛选:"))
        control_layout.addWidget(self.type_combo)
        control_layout.addSpacing(20)

        # 安装状态筛选
        self.status_combo = QComboBox()
        self.status_combo.addItems(["全部", "已安装", "未安装"])
        self.status_combo.currentTextChanged.connect(self.filter_environments)
        control_layout.addWidget(QLabel("状态筛选:"))
        control_layout.addWidget(self.status_combo)
        control_layout.addSpacing(20)

        # 检测按钮
        self.detect_btn = QPushButton("重新检测")
        self.detect_btn.clicked.connect(self.load_environments)
        control_layout.addWidget(self.detect_btn)

        control_layout.addStretch()
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 环境列表区域
        env_group = QGroupBox("开发环境列表")
        env_layout = QVBoxLayout()

        # 环境表格
        self.env_table = QTableWidget()
        self.env_table.setColumnCount(5)
        self.env_table.setHorizontalHeaderLabels(["名称", "类型", "状态", "版本", "安装路径"])
        self.env_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.env_table.setSortingEnabled(True)
        self.env_table.setAlternatingRowColors(True)
        env_layout.addWidget(self.env_table)

        env_group.setLayout(env_layout)
        layout.addWidget(env_group)

        self.setLayout(layout)

    def load_environments(self):
        """加载开发环境检测结果"""
        try:
            # 检测所有环境
            self.detected_environments = self.dev_env_detector.detect_all_environments()
            
            # 更新统计信息
            self.update_stats()
            
            # 更新表格
            self.update_table()
        except Exception as e:
            print(f"检测环境时出错: {e}")

    def update_stats(self):
        """更新统计信息"""
        stats = self.dev_env_detector.get_environment_stats(self.detected_environments)
        
        self.total_label.setText(f"总数: {stats['total']}")
        self.installed_label.setText(f"已安装: {stats['installed']}")
        self.not_installed_label.setText(f"未安装: {stats['not_installed']}")
        
        # 计算安装百分比
        if stats['total'] > 0:
            percent = (stats['installed'] / stats['total']) * 100
            self.progress_bar.setValue(round(percent))
        else:
            self.progress_bar.setValue(0)

    def update_table(self):
        """更新表格数据"""
        filtered_envs = self.detected_environments
        
        # 应用筛选
        env_type = self.type_combo.currentText()
        status = self.status_combo.currentText()
        
        if env_type != "全部":
            filtered_envs = self.dev_env_detector.filter_environments(filtered_envs, env_type=env_type)
        
        if status == "已安装":
            filtered_envs = self.dev_env_detector.filter_environments(filtered_envs, installed_only=True)
        elif status == "未安装":
            filtered_envs = [env for env in filtered_envs if not env["installed"]]
        
        # 更新表格
        self.env_table.setRowCount(len(filtered_envs))
        for i, env in enumerate(filtered_envs):
            self.env_table.setItem(i, 0, QTableWidgetItem(env['name']))
            self.env_table.setItem(i, 1, QTableWidgetItem(env['type']))
            
            # 设置状态文本和样式
            status_item = QTableWidgetItem("已安装" if env['installed'] else "未安装")
            if env['installed']:
                status_item.setForeground(Qt.green)
            else:
                status_item.setForeground(Qt.red)
            self.env_table.setItem(i, 2, status_item)
            
            self.env_table.setItem(i, 3, QTableWidgetItem(env['version'] if env['version'] else ""))
            self.env_table.setItem(i, 4, QTableWidgetItem(env['path'] if env['path'] else ""))

    def filter_environments(self):
        """根据筛选条件更新表格"""
        self.update_table()
