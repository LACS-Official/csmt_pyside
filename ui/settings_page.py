from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QPushButton, QLineEdit, QComboBox, QSpinBox, QFormLayout, QCheckBox, QTableWidget, QTableWidgetItem
from PySide6.QtCore import Qt
from modules.settings_manager import SettingsManager

class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.settings_manager = SettingsManager()
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 功能开关区域
        switch_group = QGroupBox("功能开关")
        switch_layout = QFormLayout()
        
        # 自动刷新开关
        self.auto_refresh_check = QCheckBox()
        switch_layout.addRow("自动刷新数据", self.auto_refresh_check)
        
        # 实时监控开关
        self.real_time_check = QCheckBox()
        switch_layout.addRow("实时监控", self.real_time_check)
        
        # 通知提醒开关
        self.notification_check = QCheckBox()
        switch_layout.addRow("通知提醒", self.notification_check)
        
        # 主题切换
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["亮色主题", "暗色主题"])
        switch_layout.addRow("主题设置", self.theme_combo)
        
        switch_group.setLayout(switch_layout)
        layout.addWidget(switch_group)
        
        # 参数调整区域
        param_group = QGroupBox("参数调整")
        param_layout = QFormLayout()
        
        # 刷新间隔设置
        self.refresh_spin = QSpinBox()
        self.refresh_spin.setRange(1, 10)
        self.refresh_spin.setSuffix(" 秒")
        param_layout.addRow("刷新间隔", self.refresh_spin)
        
        # 历史数据保留时长
        self.history_spin = QSpinBox()
        self.history_spin.setRange(1, 60)
        self.history_spin.setSuffix(" 分钟")
        param_layout.addRow("历史数据保留", self.history_spin)
        
        # 网络流量单位设置
        self.network_unit_combo = QComboBox()
        self.network_unit_combo.addItems(["KB/s", "MB/s", "GB/s"])
        param_layout.addRow("网络流量单位", self.network_unit_combo)
        
        param_group.setLayout(param_layout)
        layout.addWidget(param_group)
        
        # 开源软件信息区域
        oss_group = QGroupBox("开源软件信息")
        oss_layout = QVBoxLayout()
        
        # 开源软件表格
        self.oss_table = QTableWidget()
        self.oss_table.setColumnCount(4)
        self.oss_table.setHorizontalHeaderLabels(["软件名称", "版本号", "许可证", "官方链接"])
        self.oss_table.setRowCount(3)
        
        # 填充开源软件数据
        oss_data = [
            ["PySide6", "6.10.1", "LGPL v3", "https://www.qt.io/"] ,
            ["psutil", "7.1.3", "BSD", "https://github.com/giampaolo/psutil"] ,
            ["winapps", "0.2.0", "MIT", "https://github.com/nalinakshdas/winapps"]
        ]
        
        for i, (name, version, license, url) in enumerate(oss_data):
            self.oss_table.setItem(i, 0, QTableWidgetItem(name))
            self.oss_table.setItem(i, 1, QTableWidgetItem(version))
            self.oss_table.setItem(i, 2, QTableWidgetItem(license))
            self.oss_table.setItem(i, 3, QTableWidgetItem(url))
        
        oss_layout.addWidget(self.oss_table)
        oss_group.setLayout(oss_layout)
        layout.addWidget(oss_group)
        
        # 底部按钮区域
        button_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("保存设置")
        self.save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(self.save_btn)
        
        self.reset_btn = QPushButton("重置默认")
        self.reset_btn.clicked.connect(self.reset_settings)
        button_layout.addWidget(self.reset_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def load_settings(self):
        """从配置文件加载设置"""
        settings = self.settings_manager.get_all_settings()
        
        # 加载功能开关
        self.auto_refresh_check.setChecked(settings.get('auto_refresh', True))
        self.real_time_check.setChecked(settings.get('real_time_monitor', True))
        self.notification_check.setChecked(settings.get('notifications', False))
        
        # 加载主题设置
        theme = settings.get('theme', 'light')
        self.theme_combo.setCurrentIndex(0 if theme == 'light' else 1)
        
        # 加载参数设置
        self.refresh_spin.setValue(settings.get('refresh_interval', 2))
        self.history_spin.setValue(settings.get('history_duration', 5))
        
        # 加载网络单位
        network_unit = settings.get('network_unit', 'KB/s')
        self.network_unit_combo.setCurrentText(network_unit)
    
    def save_settings(self):
        """保存设置到配置文件"""
        # 保存功能开关
        self.settings_manager.set_setting('auto_refresh', self.auto_refresh_check.isChecked())
        self.settings_manager.set_setting('real_time_monitor', self.real_time_check.isChecked())
        self.settings_manager.set_setting('notifications', self.notification_check.isChecked())
        
        # 保存主题设置
        theme = 'light' if self.theme_combo.currentIndex() == 0 else 'dark'
        self.settings_manager.set_setting('theme', theme)
        
        # 保存参数设置
        self.settings_manager.set_setting('refresh_interval', self.refresh_spin.value())
        self.settings_manager.set_setting('history_duration', self.history_spin.value())
        
        # 保存网络单位
        self.settings_manager.set_setting('network_unit', self.network_unit_combo.currentText())
        
        # 应用设置
        self.settings_manager.apply_settings()
    
    def reset_settings(self):
        """重置为默认设置"""
        self.settings_manager.reset_settings()
        self.load_settings()
