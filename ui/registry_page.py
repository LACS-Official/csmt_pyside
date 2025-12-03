from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QTreeWidget, QTreeWidgetItem, QTableWidget, QTableWidgetItem, QPushButton, QLineEdit, QDialog, QFormLayout, QComboBox
from modules.registry_manager import RegistryManager

class RegistryPage(QWidget):
    def __init__(self):
        super().__init__()
        self.registry_manager = RegistryManager()
        self.current_key_path = ""
        self.init_ui()
        self.load_registry_tree()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 顶部操作区域
        top_layout = QHBoxLayout()
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索注册表项...")
        top_layout.addWidget(self.search_edit)
        
        self.export_btn = QPushButton("导出")
        self.export_btn.clicked.connect(self.export_registry)
        top_layout.addWidget(self.export_btn)
        
        self.import_btn = QPushButton("导入")
        self.import_btn.clicked.connect(self.import_registry)
        top_layout.addWidget(self.import_btn)
        
        layout.addLayout(top_layout)
        
        # 主内容区域
        main_layout = QHBoxLayout()
        
        # 注册表树状结构
        tree_group = QGroupBox("注册表结构")
        tree_layout = QVBoxLayout()
        
        self.registry_tree = QTreeWidget()
        self.registry_tree.setHeaderLabel("注册表键")
        self.registry_tree.itemClicked.connect(self.on_tree_item_clicked)
        tree_layout.addWidget(self.registry_tree)
        
        tree_group.setLayout(tree_layout)
        main_layout.addWidget(tree_group, 1)
        
        # 键值对列表
        values_group = QGroupBox("键值对")
        values_layout = QVBoxLayout()
        
        self.values_table = QTableWidget()
        self.values_table.setColumnCount(3)
        self.values_table.setHorizontalHeaderLabels(["名称", "数据", "类型"])
        values_layout.addWidget(self.values_table)
        
        # 键值操作按钮
        value_button_layout = QHBoxLayout()
        
        self.add_value_btn = QPushButton("添加")
        value_button_layout.addWidget(self.add_value_btn)
        
        self.edit_value_btn = QPushButton("编辑")
        value_button_layout.addWidget(self.edit_value_btn)
        
        self.delete_value_btn = QPushButton("删除")
        value_button_layout.addWidget(self.delete_value_btn)
        
        value_button_layout.addStretch()
        values_layout.addLayout(value_button_layout)
        
        values_group.setLayout(values_layout)
        main_layout.addWidget(values_group, 2)
        
        layout.addLayout(main_layout)
        
        self.setLayout(layout)
    
    def load_registry_tree(self):
        """加载注册表树状结构"""
        # 清空现有内容
        self.registry_tree.clear()
        
        # 添加根键
        root_keys = list(self.registry_manager.root_keys.keys())
        for root_key in root_keys:
            root_item = QTreeWidgetItem([root_key])
            root_item.setData(0, 1, root_key)  # 存储完整路径
            # 添加子键
            subkeys = self.registry_manager.get_subkeys(root_key)
            for subkey in subkeys[:10]:  # 只显示前10个子键，避免加载过慢
                subkey_item = QTreeWidgetItem([subkey])
                subkey_item.setData(0, 1, f"{root_key}\{subkey}")
                root_item.addChild(subkey_item)
            self.registry_tree.addTopLevelItem(root_item)
    
    def on_tree_item_clicked(self, item, column):
        """树节点点击事件"""
        self.current_key_path = item.data(0, 1)
        self.load_values(self.current_key_path)
        
        # 动态加载子键
        if item.childCount() == 0:
            subkeys = self.registry_manager.get_subkeys(self.current_key_path)
            for subkey in subkeys:
                subkey_item = QTreeWidgetItem([subkey])
                subkey_item.setData(0, 1, f"{self.current_key_path}\{subkey}")
                item.addChild(subkey_item)
    
    def load_values(self, key_path):
        """加载键值对"""
        values = self.registry_manager.get_values(key_path)
        
        self.values_table.setRowCount(len(values))
        for i, value in enumerate(values):
            self.values_table.setItem(i, 0, QTableWidgetItem(value['name']))
            self.values_table.setItem(i, 1, QTableWidgetItem(str(value['value'])))
            self.values_table.setItem(i, 2, QTableWidgetItem(value['type']))
    
    def export_registry(self):
        """导出注册表"""
        if self.current_key_path:
            file_path = f"{self.current_key_path.replace('\\', '_')}.reg"
            self.registry_manager.export_registry(self.current_key_path, file_path)
    
    def import_registry(self):
        """导入注册表"""
        # 这里可以添加文件选择对话框
        pass
    
    def add_value(self):
        """添加键值对"""
        pass
    
    def edit_value(self):
        """编辑键值对"""
        pass
    
    def delete_value(self):
        """删除键值对"""
        pass