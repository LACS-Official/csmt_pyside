from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QComboBox, QLineEdit, QDialog, QFormLayout, QAbstractItemView, QSplitter, QListWidget, QListWidgetItem, QProgressBar, QTabWidget, QTextEdit, QMessageBox, QMenu
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from modules.package_manager import PackageManager

class PackageManagerPage(QWidget):
    def __init__(self):
        super().__init__()
        self.package_manager = PackageManager()
        self.installed_packages = []
        self.search_results = []
        self.selected_package = None
        self.current_manager = ""
        self.available_managers = []
        self.operation_log = []
        self.init_ui()
        self.load_managers()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(10, 10, 10, 10)

        # 顶部控制区域
        control_group = QGroupBox("包管理器控制")
        control_layout = QHBoxLayout()

        # 包管理器选择
        self.manager_combo = QComboBox()
        self.manager_combo.currentTextChanged.connect(self.on_manager_changed)
        control_layout.addWidget(QLabel("选择包管理器:"))
        control_layout.addWidget(self.manager_combo)
        control_layout.addSpacing(20)

        # 搜索框
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索包...")
        self.search_edit.returnPressed.connect(self.search_packages)
        control_layout.addWidget(QLabel("搜索:"))
        control_layout.addWidget(self.search_edit)
        control_layout.addSpacing(20)

        # 搜索按钮
        self.search_btn = QPushButton("搜索")
        self.search_btn.clicked.connect(self.search_packages)
        control_layout.addWidget(self.search_btn)
        control_layout.addSpacing(20)

        # 刷新按钮
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.clicked.connect(self.load_packages)
        control_layout.addWidget(self.refresh_btn)

        control_group.setLayout(control_layout)
        layout.addWidget(control_group)

        # 主内容区域
        main_splitter = QSplitter(Qt.Vertical)

        # 包列表区域
        package_group = QGroupBox("包列表")
        package_layout = QHBoxLayout()

        # 左侧标签页
        self.package_tabs = QTabWidget()

        # 已安装包标签
        self.installed_tab = QWidget()
        installed_layout = QVBoxLayout(self.installed_tab)

        self.installed_table = QTableWidget()
        self.installed_table.setColumnCount(4)
        self.installed_table.setHorizontalHeaderLabels(["包名", "版本", "管理器", "操作"])
        self.installed_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.installed_table.setSortingEnabled(True)
        self.installed_table.setAlternatingRowColors(True)
        self.installed_table.itemSelectionChanged.connect(self.on_package_selected)
        installed_layout.addWidget(self.installed_table)

        self.package_tabs.addTab(self.installed_tab, "已安装包")

        # 搜索结果标签
        self.search_tab = QWidget()
        search_layout = QVBoxLayout(self.search_tab)

        self.search_table = QTableWidget()
        self.search_table.setColumnCount(4)
        self.search_table.setHorizontalHeaderLabels(["包名", "版本", "管理器", "操作"])
        self.search_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.search_table.setSortingEnabled(True)
        self.search_table.setAlternatingRowColors(True)
        self.search_table.itemSelectionChanged.connect(self.on_search_package_selected)
        search_layout.addWidget(self.search_table)

        self.package_tabs.addTab(self.search_tab, "搜索结果")

        # 更新可用标签
        self.updates_tab = QWidget()
        updates_layout = QVBoxLayout(self.updates_tab)

        self.updates_table = QTableWidget()
        self.updates_table.setColumnCount(5)
        self.updates_table.setHorizontalHeaderLabels(["包名", "当前版本", "最新版本", "管理器", "操作"])
        self.updates_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.updates_table.setSortingEnabled(True)
        self.updates_table.setAlternatingRowColors(True)
        updates_layout.addWidget(self.updates_table)

        self.package_tabs.addTab(self.updates_tab, "可用更新")

        package_layout.addWidget(self.package_tabs)

        # 右侧包详情区域
        self.detail_group = QGroupBox("包详情")
        detail_layout = QVBoxLayout()

        # 包信息
        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        detail_layout.addWidget(self.detail_text)

        # 依赖关系
        self.dependencies_list = QListWidget()
        self.dependencies_list.setMaximumHeight(150)
        detail_layout.addWidget(QLabel("依赖关系:"))
        detail_layout.addWidget(self.dependencies_list)

        self.detail_group.setLayout(detail_layout)
        self.detail_group.setEnabled(False)

        package_layout.addWidget(self.detail_group, 1)
        package_group.setLayout(package_layout)

        main_splitter.addWidget(package_group)

        # 批量操作区域
        batch_group = QGroupBox("批量操作")
        batch_layout = QHBoxLayout()

        self.select_all_btn = QPushButton("全选")
        self.select_all_btn.clicked.connect(self.select_all)
        batch_layout.addWidget(self.select_all_btn)

        self.deselect_all_btn = QPushButton("取消全选")
        self.deselect_all_btn.clicked.connect(self.deselect_all)
        batch_layout.addWidget(self.deselect_all_btn)

        self.batch_update_btn = QPushButton("批量更新")
        self.batch_update_btn.clicked.connect(self.batch_update)
        batch_layout.addWidget(self.batch_update_btn)

        self.batch_uninstall_btn = QPushButton("批量卸载")
        self.batch_uninstall_btn.clicked.connect(self.batch_uninstall)
        batch_layout.addWidget(self.batch_uninstall_btn)

        batch_group.setLayout(batch_layout)
        main_splitter.addWidget(batch_group)

        # 日志区域
        log_group = QGroupBox("操作日志")
        log_layout = QVBoxLayout()

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        log_layout.addWidget(self.log_text)

        log_group.setLayout(log_layout)
        main_splitter.addWidget(log_group)

        layout.addWidget(main_splitter)

        self.setLayout(layout)

    def load_managers(self):
        self.available_managers = self.package_manager.get_available_managers()
        self.manager_combo.clear()
        for manager in self.available_managers:
            self.manager_combo.addItem(f"{manager['name']} ({manager['language']})")
        if self.available_managers:
            self.current_manager = self.available_managers[0]["name"]
            self.load_packages()

    def on_manager_changed(self, text):
        if text:
            for manager in self.available_managers:
                if manager['name'] in text:
                    self.current_manager = manager['name']
                    self.load_packages()
                    break

    def load_packages(self):
        if not self.current_manager:
            return

        self.installed_packages = self.package_manager.get_installed_packages(self.current_manager)
        self.update_installed_table()
        self.check_updates()

    def update_installed_table(self):
        self.installed_table.setRowCount(0)
        for i, package in enumerate(self.installed_packages):
            self.installed_table.insertRow(i)
            self.installed_table.setItem(i, 0, QTableWidgetItem(package['name']))
            self.installed_table.setItem(i, 1, QTableWidgetItem(package['version']))
            self.installed_table.setItem(i, 2, QTableWidgetItem(package['manager']))

            # 添加操作按钮
            btn_layout = QHBoxLayout()
            update_btn = QPushButton("更新")
            update_btn.setFixedWidth(60)
            update_btn.clicked.connect(lambda checked, p=package: self.update_package(p))
            btn_layout.addWidget(update_btn)

            uninstall_btn = QPushButton("卸载")
            uninstall_btn.setFixedWidth(60)
            uninstall_btn.clicked.connect(lambda checked, p=package: self.uninstall_package(p))
            btn_layout.addWidget(uninstall_btn)

            btn_widget = QWidget()
            btn_widget.setLayout(btn_layout)
            self.installed_table.setCellWidget(i, 3, btn_widget)

    def search_packages(self):
        if not self.current_manager:
            return

        keyword = self.search_edit.text().strip()
        if not keyword:
            return

        self.search_results = self.package_manager.search_packages(self.current_manager, keyword)
        self.update_search_table()
        self.package_tabs.setCurrentIndex(1)

    def update_search_table(self):
        self.search_table.setRowCount(0)
        for i, package in enumerate(self.search_results):
            self.search_table.insertRow(i)
            self.search_table.setItem(i, 0, QTableWidgetItem(package['name']))
            self.search_table.setItem(i, 1, QTableWidgetItem(package['version']))
            self.search_table.setItem(i, 2, QTableWidgetItem(package['manager']))

            # 添加安装按钮
            install_btn = QPushButton("安装")
            install_btn.setFixedWidth(60)
            install_btn.clicked.connect(lambda checked, p=package: self.install_package(p))

            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.addWidget(install_btn)
            btn_layout.setContentsMargins(0, 0, 0, 0)
            self.search_table.setCellWidget(i, 3, btn_widget)

    def on_package_selected(self):
        selected_row = self.installed_table.currentRow()
        if selected_row >= 0:
            package_name = self.installed_table.item(selected_row, 0).text()
            for package in self.installed_packages:
                if package['name'] == package_name:
                    self.selected_package = package
                    self.show_package_info(package)
                    self.detail_group.setEnabled(True)
                    break

    def on_search_package_selected(self):
        selected_row = self.search_table.currentRow()
        if selected_row >= 0:
            package_name = self.search_table.item(selected_row, 0).text()
            for package in self.search_results:
                if package['name'] == package_name:
                    self.selected_package = package
                    self.show_package_info(package)
                    self.detail_group.setEnabled(True)
                    break

    def show_package_info(self, package):
        info = self.package_manager.get_package_info(package['manager'], package['name'])
        if info:
            text = f"包名: {info.get('name', '')}\n"
            text += f"版本: {info.get('version', '')}\n"
            text += f"描述: {info.get('description', '')}\n"
            text += f"主页: {info.get('homepage', '')}\n"
            text += f"作者: {info.get('author', '')}\n"
            text += f"许可证: {info.get('license', '')}\n"
            text += f"管理器: {info.get('manager', '')}\n"
            self.detail_text.setText(text)

            # 更新依赖列表
            self.dependencies_list.clear()
            dependencies = info.get('dependencies', [])
            for dep in dependencies:
                item = QListWidgetItem(dep)
                self.dependencies_list.addItem(item)
        else:
            self.detail_text.setText("无法获取包详细信息")
            self.dependencies_list.clear()

    def install_package(self, package):
        if not package:
            return

        result = self.package_manager.install_package(package['manager'], package['name'], package.get('version', ''))
        self.log_operation(f"安装包 {package['name']}: {'成功' if result['success'] else '失败'}")

        if result['success']:
            QMessageBox.information(self, "安装成功", f"包 {package['name']} 安装成功")
            self.load_packages()
        else:
            QMessageBox.error(self, "安装失败", f"包 {package['name']} 安装失败: {result['error']}")

    def update_package(self, package):
        if not package:
            return

        result = self.package_manager.update_package(package['manager'], package['name'])
        self.log_operation(f"更新包 {package['name']}: {'成功' if result['success'] else '失败'}")

        if result['success']:
            QMessageBox.information(self, "更新成功", f"包 {package['name']} 更新成功")
            self.load_packages()
        else:
            QMessageBox.error(self, "更新失败", f"包 {package['name']} 更新失败: {result['error']}")

    def uninstall_package(self, package):
        if not package:
            return

        reply = QMessageBox.question(self, "确认卸载", f"确定要卸载包 {package['name']} 吗?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            result = self.package_manager.uninstall_package(package['manager'], package['name'])
            self.log_operation(f"卸载包 {package['name']}: {'成功' if result['success'] else '失败'}")

            if result['success']:
                QMessageBox.information(self, "卸载成功", f"包 {package['name']} 卸载成功")
                self.load_packages()
            else:
                QMessageBox.error(self, "卸载失败", f"包 {package['name']} 卸载失败: {result['error']}")

    def check_updates(self):
        if not self.current_manager:
            return

        updates = self.package_manager.check_updates(self.current_manager)
        self.update_updates_table(updates)

    def update_updates_table(self, updates):
        self.updates_table.setRowCount(0)
        for i, update in enumerate(updates):
            self.updates_table.insertRow(i)
            self.updates_table.setItem(i, 0, QTableWidgetItem(update['name']))
            self.updates_table.setItem(i, 1, QTableWidgetItem(update['current_version']))
            self.updates_table.setItem(i, 2, QTableWidgetItem(update['latest_version']))
            self.updates_table.setItem(i, 3, QTableWidgetItem(update['manager']))

            # 添加更新按钮
            update_btn = QPushButton("更新")
            update_btn.setFixedWidth(60)
            update_btn.clicked.connect(lambda checked, u=update: self.update_package_by_name(u))

            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.addWidget(update_btn)
            btn_layout.setContentsMargins(0, 0, 0, 0)
            self.updates_table.setCellWidget(i, 4, btn_widget)

    def update_package_by_name(self, update):
        result = self.package_manager.update_package(update['manager'], update['name'])
        self.log_operation(f"更新包 {update['name']}: {'成功' if result['success'] else '失败'}")

        if result['success']:
            QMessageBox.information(self, "更新成功", f"包 {update['name']} 更新成功")
            self.load_packages()
        else:
            QMessageBox.error(self, "更新失败", f"包 {update['name']} 更新失败: {result['error']}")

    def select_all(self):
        current_table = self.get_current_table()
        if current_table:
            current_table.selectAll()

    def deselect_all(self):
        current_table = self.get_current_table()
        if current_table:
            current_table.clearSelection()

    def get_current_table(self):
        current_index = self.package_tabs.currentIndex()
        if current_index == 0:
            return self.installed_table
        elif current_index == 1:
            return self.search_table
        elif current_index == 2:
            return self.updates_table
        return None

    def batch_update(self):
        current_table = self.get_current_table()
        if not current_table:
            return

        selected_rows = set()
        for item in current_table.selectedItems():
            selected_rows.add(item.row())

        if not selected_rows:
            QMessageBox.information(self, "批量更新", "请先选择要更新的包")
            return

        success_count = 0
        fail_count = 0

        for row in selected_rows:
            if current_table == self.installed_table:
                package_name = current_table.item(row, 0).text()
                result = self.package_manager.update_package(self.current_manager, package_name)
                if result['success']:
                    success_count += 1
                else:
                    fail_count += 1
            elif current_table == self.updates_table:
                package_name = current_table.item(row, 0).text()
                result = self.package_manager.update_package(self.current_manager, package_name)
                if result['success']:
                    success_count += 1
                else:
                    fail_count += 1

        self.load_packages()
        self.log_operation(f"批量更新完成: 成功 {success_count} 个, 失败 {fail_count} 个")
        QMessageBox.information(self, "批量更新完成", f"批量更新完成: 成功 {success_count} 个, 失败 {fail_count} 个")

    def batch_uninstall(self):
        current_table = self.get_current_table()
        if not current_table:
            return

        selected_rows = set()
        for item in current_table.selectedItems():
            selected_rows.add(item.row())

        if not selected_rows:
            QMessageBox.information(self, "批量卸载", "请先选择要卸载的包")
            return

        reply = QMessageBox.question(self, "确认批量卸载", f"确定要卸载选中的 {len(selected_rows)} 个包吗?", QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        success_count = 0
        fail_count = 0

        for row in selected_rows:
            if current_table == self.installed_table:
                package_name = current_table.item(row, 0).text()
                result = self.package_manager.uninstall_package(self.current_manager, package_name)
                if result['success']:
                    success_count += 1
                else:
                    fail_count += 1
            elif current_table == self.search_table:
                package_name = current_table.item(row, 0).text()
                result = self.package_manager.uninstall_package(self.current_manager, package_name)
                if result['success']:
                    success_count += 1
                else:
                    fail_count += 1

        self.load_packages()
        self.log_operation(f"批量卸载完成: 成功 {success_count} 个, 失败 {fail_count} 个")
        QMessageBox.information(self, "批量卸载完成", f"批量卸载完成: 成功 {success_count} 个, 失败 {fail_count} 个")

    def log_operation(self, message):
        self.operation_log.append(message)
        self.log_text.append(message)
        if len(self.operation_log) > 100:
            self.operation_log = self.operation_log[-100:]
