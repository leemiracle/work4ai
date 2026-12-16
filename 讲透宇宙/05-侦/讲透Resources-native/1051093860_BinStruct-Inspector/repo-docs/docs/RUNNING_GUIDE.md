# 运行指南 / Running Guide

## 中文说明

### 安装依赖
```bash
cd e:\Games\ぶるーすきんの森_B_ver1.05\Tools
pip install -r requirements.txt
```

### 运行程序
```bash
python main.py
```

### 项目结构说明

```
Tools/
├── main.py                     # 程序入口
├── datastructure_inspector.py  # 原始单文件版本（保留作参考）
├── requirements.txt            # Python 依赖包
├── README.md                   # 英文文档
├── plugins/                    # 插件目录
│   ├── magic.py               # 魔数检测插件
│   └── string_fixed.py        # 固定长度字符串插件
└── src/                        # 源代码目录
    ├── __init__.py
    ├── core/                   # 核心功能模块
    │   ├── __init__.py
    │   ├── datatypes.py       # 数据类型定义（基础类型）
    │   ├── param_ref.py       # 参数引用系统（$ref:path）
    │   ├── registry.py        # 类型注册表和工厂
    │   ├── plugin_loader.py   # 插件加载系统
    │   └── parser.py          # 二进制解析器
    ├── models/                 # 数据模型
    │   ├── __init__.py
    │   ├── field_node.py      # 字段节点模型
    │   └── parsed_row.py      # 解析结果行
    └── gui/                    # 图形界面组件
        ├── __init__.py
        ├── main_window.py     # 主窗口
        ├── field_tree.py      # 字段树编辑器
        ├── property_editor.py # 属性编辑器
        ├── parsed_table.py    # 解析结果表格
        ├── hex_view.py        # 十六进制查看器
        ├── enum_editor.py     # 枚举编辑对话框
        └── helpers.py         # 辅助函数
```

### 模块化改进

1. **分层架构**
   - `core/`: 核心解析引擎，独立于GUI
   - `models/`: 数据模型，连接core和gui
   - `gui/`: 图形界面组件，可独立测试

2. **可维护性提升**
   - 单一职责：每个文件专注一个功能
   - 依赖清晰：通过 `__init__.py` 明确暴露接口
   - 易于测试：核心逻辑与界面分离

3. **扩展性增强**
   - 插件系统独立模块
   - 类型注册表统一管理
   - GUI组件可单独替换

### 与原版对比

| 特性 | 原版 | 模块化版本 |
|------|------|-----------|
| 文件数 | 1个（1396行） | 16个文件 |
| 可维护性 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| 可测试性 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| 扩展性 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 代码复用 | ⭐⭐ | ⭐⭐⭐⭐ |

---

## English Guide

### Installation
```bash
cd e:\Games\ぶるーすきんの森_B_ver1.05\Tools
pip install -r requirements.txt
```

### Run
```bash
python main.py
```

### Architecture Overview

The application follows a clean **three-layer architecture**:

1. **Core Layer** (`src/core/`)
   - Pure Python logic, no GUI dependencies
   - Binary parsing, type system, plugin loading
   - Can be used as a library

2. **Model Layer** (`src/models/`)
   - Data transfer objects
   - Bridge between core and GUI

3. **GUI Layer** (`src/gui/`)
   - PySide6 widgets
   - User interaction handling
   - Visual representation

### Key Improvements

✅ **Separation of Concerns**: Each module has a single, well-defined purpose
✅ **Testability**: Core logic can be tested without GUI
✅ **Maintainability**: Easy to locate and modify specific functionality
✅ **Extensibility**: Plugin system is cleanly separated
✅ **Reusability**: Core parsing engine can be used in other projects

### Migration Notes

The original `datastructure_inspector.py` has been kept for reference. The new modular version maintains 100% feature compatibility while providing better code organization.
