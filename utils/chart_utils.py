from PySide6.QtCharts import QChart, QChartView, QLineSeries, QPieSeries, QPieSlice, QValueAxis, QCategoryAxis
from PySide6.QtGui import QPainter, QColor, QPen
from PySide6.QtCore import Qt, QPointF

class ChartUtils:
    @staticmethod
    def create_line_chart(title, x_label, y_label, data_points, color=QColor(0, 120, 215)):
        """创建折线图"""
        chart = QChart()
        chart.setTitle(title)
        chart.legend().hide()
        chart.setAnimationOptions(QChart.SeriesAnimations)
        
        # 创建系列
        series = QLineSeries()
        pen = QPen(color)
        pen.setWidth(2)
        series.setPen(pen)
        
        # 添加数据点
        for i, value in enumerate(data_points):
            series.append(i, value)
        
        chart.addSeries(series)
        
        # 创建坐标轴
        x_axis = QValueAxis()
        x_axis.setTitleText(x_label)
        x_axis.setLabelFormat("%.0f")
        x_axis.setTickCount(11)
        
        y_axis = QValueAxis()
        y_axis.setTitleText(y_label)
        y_axis.setRange(0, 100)
        y_axis.setLabelFormat("%.0f%%")
        y_axis.setTickCount(11)
        
        chart.addAxis(x_axis, Qt.AlignBottom)
        chart.addAxis(y_axis, Qt.AlignLeft)
        series.attachAxis(x_axis)
        series.attachAxis(y_axis)
        
        # 创建图表视图
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)
        
        return chart_view
    
    @staticmethod
    def create_pie_chart(title, data_dict, colors=None):
        """创建饼图"""
        chart = QChart()
        chart.setTitle(title)
        chart.setAnimationOptions(QChart.SeriesAnimations)
        
        # 创建系列
        series = QPieSeries()
        
        # 默认颜色
        default_colors = [
            QColor(0, 120, 215),
            QColor(50, 190, 120),
            QColor(240, 170, 50),
            QColor(230, 70, 80),
            QColor(150, 90, 200),
            QColor(120, 120, 120)
        ]
        
        # 添加数据
        for i, (label, value) in enumerate(data_dict.items()):
            slice = QPieSlice(label, value)
            if colors and i < len(colors):
                slice.setColor(colors[i])
            else:
                slice.setColor(default_colors[i % len(default_colors)])
            slice.setLabel(f"{label}: {value:.1f} GB")
            series.append(slice)
        
        chart.addSeries(series)
        chart.legend().setAlignment(Qt.AlignBottom)
        
        # 创建图表视图
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)
        
        return chart_view
    
    @staticmethod
    def create_gauge_chart(title, value, max_value=100, color=QColor(0, 120, 215)):
        """创建仪表盘图表（使用环形图模拟）"""
        chart = QChart()
        chart.setTitle(title)
        chart.setAnimationOptions(QChart.SeriesAnimations)
        
        # 创建系列
        series = QPieSeries()
        series.setHoleSize(0.7)
        
        # 添加背景和值切片
        background_slice = QPieSlice("", max_value)
        background_slice.setColor(QColor(220, 220, 220))
        background_slice.setLabelVisible(False)
        
        value_slice = QPieSlice("", value)
        value_slice.setColor(color)
        value_slice.setLabel(f"{value:.1f}%")
        value_slice.setLabelVisible(True)
        value_slice.setLabelFont(chart.titleFont())
        
        series.append(background_slice)
        series.append(value_slice)
        
        chart.addSeries(series)
        chart.legend().hide()
        
        # 创建图表视图
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)
        
        return chart_view
    
    @staticmethod
    def create_dual_line_chart(title, x_label, y_label, data1, data2, label1, label2, color1=QColor(0, 120, 215), color2=QColor(50, 190, 120)):
        """创建双折线图"""
        chart = QChart()
        chart.setTitle(title)
        chart.setAnimationOptions(QChart.SeriesAnimations)
        
        # 创建第一个系列
        series1 = QLineSeries()
        series1.setName(label1)
        pen1 = QPen(color1)
        pen1.setWidth(2)
        series1.setPen(pen1)
        
        # 创建第二个系列
        series2 = QLineSeries()
        series2.setName(label2)
        pen2 = QPen(color2)
        pen2.setWidth(2)
        series2.setPen(pen2)
        
        # 添加数据点
        for i, (value1, value2) in enumerate(zip(data1, data2)):
            series1.append(i, value1)
            series2.append(i, value2)
        
        chart.addSeries(series1)
        chart.addSeries(series2)
        
        # 创建坐标轴
        x_axis = QValueAxis()
        x_axis.setTitleText(x_label)
        x_axis.setLabelFormat("%.0f")
        x_axis.setTickCount(11)
        
        y_axis = QValueAxis()
        y_axis.setTitleText(y_label)
        y_axis.setLabelFormat("%.0f")
        y_axis.setTickCount(11)
        
        chart.addAxis(x_axis, Qt.AlignBottom)
        chart.addAxis(y_axis, Qt.AlignLeft)
        
        series1.attachAxis(x_axis)
        series1.attachAxis(y_axis)
        series2.attachAxis(x_axis)
        series2.attachAxis(y_axis)
        
        chart.legend().setAlignment(Qt.AlignBottom)
        
        # 创建图表视图
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)
        
        return chart_view
