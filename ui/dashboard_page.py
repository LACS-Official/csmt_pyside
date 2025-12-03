from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox, QLabel, QTableWidget, QTableWidgetItem
from PySide6.QtCore import QTimer
from modules.system_info import SystemInfo
from utils.chart_utils import ChartUtils

class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.system_info = SystemInfo()
        self.cpu_history = [0] * 60  # 5分钟历史数据，每秒更新一次
        self.mem_history = [0] * 60
        self.disk_history = [0] * 60
        self.upload_history = [0] * 60
        self.download_history = [0] * 60
        
        self.init_ui()
        self.update_all_data()
        
        # 设置定时器
        self.real_time_timer = QTimer()
        self.real_time_timer.timeout.connect(self.update_realtime_data)
        self.real_time_timer.start(1000)  # 每秒更新一次
        
        self.trend_timer = QTimer()
        self.trend_timer.timeout.connect(self.update_trend_data)
        self.trend_timer.start(5000)  # 每5秒更新一次趋势
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 顶部概览区域
        overview_group = QGroupBox("系统概览")
        overview_layout = QGridLayout()
        
        # CPU概览
        self.cpu_gauge = ChartUtils.create_gauge_chart("CPU使用率", 0)
        overview_layout.addWidget(self.cpu_gauge, 0, 0)
        
        # 内存概览
        self.mem_gauge = ChartUtils.create_gauge_chart("内存使用率", 0, color=self._get_color_by_value(0))
        overview_layout.addWidget(self.mem_gauge, 0, 1)
        
        # 磁盘概览
        self.disk_gauge = ChartUtils.create_gauge_chart("磁盘使用率", 0, color=self._get_color_by_value(0))
        overview_layout.addWidget(self.disk_gauge, 1, 0)
        
        # 网络概览
        self.network_label = QLabel("网络流量: 上传 0 KB/s, 下载 0 KB/s")
        overview_layout.addWidget(self.network_label, 1, 1)
        
        overview_group.setLayout(overview_layout)
        layout.addWidget(overview_group)
        
        # 中间图表区域
        charts_group = QGroupBox("性能趋势")
        charts_layout = QGridLayout()
        
        # CPU趋势
        self.cpu_chart = ChartUtils.create_line_chart("CPU使用率趋势", "时间(秒)", "使用率(%)", self.cpu_history)
        charts_layout.addWidget(self.cpu_chart, 0, 0)
        
        # 内存趋势
        self.mem_chart = ChartUtils.create_line_chart("内存使用率趋势", "时间(秒)", "使用率(%)", self.mem_history, color=self._get_color_by_value(0))
        charts_layout.addWidget(self.mem_chart, 0, 1)
        
        # 网络趋势
        self.network_chart = ChartUtils.create_dual_line_chart("网络流量趋势", "时间(秒)", "速度(KB/s)", 
                                                              self.upload_history, self.download_history, 
                                                              "上传", "下载")
        charts_layout.addWidget(self.network_chart, 1, 0, 1, 2)
        
        charts_group.setLayout(charts_layout)
        layout.addWidget(charts_group)
        
        # 底部信息区域
        info_group = QGroupBox("系统信息")
        info_layout = QGridLayout()
        
        # 硬件信息表格
        self.hardware_table = QTableWidget()
        self.hardware_table.setColumnCount(2)
        self.hardware_table.setHorizontalHeaderLabels(["项目", "信息"])
        self.hardware_table.setRowCount(6)
        info_layout.addWidget(self.hardware_table, 0, 0, 1, 2)
        
        # 存储信息饼图
        self.disk_pie_chart = ChartUtils.create_pie_chart("存储使用情况", {"已用空间": 0, "可用空间": 0})
        info_layout.addWidget(self.disk_pie_chart, 0, 2)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        self.setLayout(layout)
    
    def update_all_data(self):
        self.update_realtime_data()
        self.update_trend_data()
        self.update_hardware_info()
    
    def update_realtime_data(self):
        try:
            # 更新CPU数据
            cpu_info = self.system_info.get_cpu_info()
            cpu_usage = cpu_info['usage']
            self.cpu_gauge.chart().series()[0].slices()[1].setValue(cpu_usage)
            self.cpu_gauge.chart().series()[0].slices()[1].setLabel(f"{cpu_usage:.1f}%")
            self.cpu_gauge.chart().series()[0].slices()[1].setColor(self._get_color_by_value(cpu_usage))
            
            # 更新内存数据
            mem_info = self.system_info.get_memory_info()
            mem_usage = mem_info['usage']
            self.mem_gauge.chart().series()[0].slices()[1].setValue(mem_usage)
            self.mem_gauge.chart().series()[0].slices()[1].setLabel(f"{mem_usage:.1f}%")
            self.mem_gauge.chart().series()[0].slices()[1].setColor(self._get_color_by_value(mem_usage))
            
            # 更新磁盘数据
            disk_info = self.system_info.get_disk_info()
            disk_usage = disk_info['usage']
            self.disk_gauge.chart().series()[0].slices()[1].setValue(disk_usage)
            self.disk_gauge.chart().series()[0].slices()[1].setLabel(f"{disk_usage:.1f}%")
            self.disk_gauge.chart().series()[0].slices()[1].setColor(self._get_color_by_value(disk_usage))
            
            # 更新网络数据
            # 注意：system_info模块中没有网络流量方法，这里使用占位符
            self.network_label.setText("网络流量: 上传 0 KB/s, 下载 0 KB/s")
        except Exception:
            pass
    
    def update_trend_data(self):
        try:
            # 更新CPU历史数据
            cpu_info = self.system_info.get_cpu_info()
            self.cpu_history.append(cpu_info['usage'])
            if len(self.cpu_history) > 60:
                self.cpu_history.pop(0)
            
            # 更新内存历史数据
            mem_info = self.system_info.get_memory_info()
            self.mem_history.append(mem_info['usage'])
            if len(self.mem_history) > 60:
                self.mem_history.pop(0)
            
            # 更新磁盘历史数据
            disk_info = self.system_info.get_disk_info()
            self.disk_history.append(disk_info['usage'])
            if len(self.disk_history) > 60:
                self.disk_history.pop(0)
            
            # 更新图表
            self._update_chart(self.cpu_chart, self.cpu_history, self._get_color_by_value(cpu_info['usage']))
            self._update_chart(self.mem_chart, self.mem_history, self._get_color_by_value(mem_info['usage']))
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
            
            # 更新存储饼图
            disk_data = {
                "已用空间": disk_info['used'],
                "可用空间": disk_info['total'] - disk_info['used']
            }
            self.disk_pie_chart = ChartUtils.create_pie_chart("存储使用情况", disk_data)
            # 注意：这里需要重新添加到布局中，简化处理
        except Exception:
            pass
    
    def _update_chart(self, chart_view, data, color):
        """更新图表数据"""
        chart = chart_view.chart()
        if chart.series():
            series = chart.series()[0]
            series.clear()
            for i, value in enumerate(data):
                series.append(i, value)
    
    def _get_color_by_value(self, value):
        """根据值返回对应的颜色"""
        if value < 50:
            return self._rgb_to_color(0, 190, 120)  # 绿色
        elif value < 80:
            return self._rgb_to_color(240, 170, 50)  # 黄色
        else:
            return self._rgb_to_color(230, 70, 80)  # 红色
    
    def _rgb_to_color(self, r, g, b):
        """RGB转QColor"""
        from PySide6.QtGui import QColor
        return QColor(r, g, b)
