# Binary Structure Inspector - 模块化版本

## 快速开始 / Quick Start

### Windows
```bash
run.bat
```

### Linux/Mac
```bash
chmod +x run.sh
./run.sh
```

### 手动运行 / Manual
```bash
pip install -r requirements.txt
python main.py
```

## 项目文件说明 / Project Files

### 📁 核心程序文件 / Core Program Files
- `main.py` - 程序入口 / Application entry point
- `requirements.txt` - Python依赖 / Python dependencies
- `run.bat` / `run.sh` - 快速启动脚本 / Quick start scripts

### 📁 源代码 / Source Code
```
src/
├── core/           核心解析引擎 / Core parsing engine
│   ├── datatypes.py      数据类型定义 / Data type definitions
│   ├── param_ref.py      参数引用系统 / Parameter reference system
│   ├── registry.py       类型注册表 / Type registry
│   ├── plugin_loader.py  插件加载器 / Plugin loader
│   └── parser.py         二进制解析器 / Binary parser
├── models/         数据模型 / Data models
│   ├── field_node.py     字段节点 / Field node
│   └── parsed_row.py     解析结果行 / Parsed result row
└── gui/            图形界面 / Graphical interface
    ├── main_window.py    主窗口 / Main window
    ├── field_tree.py     字段树 / Field tree
    ├── property_editor.py 属性编辑器 / Property editor
    ├── parsed_table.py   结果表格 / Result table
    ├── hex_view.py       十六进制视图 / Hex viewer
    ├── enum_editor.py    枚举编辑器 / Enum editor
    └── helpers.py        辅助函数 / Helper functions
```

### 📁 插件 / Plugins
```
plugins/
├── magic.py          魔数检测 / Magic number detection
└── string_fixed.py   固定长度字符串 / Fixed-length string
```

### 📁 文档 / Documentation
- `README.md` - 项目介绍和使用说明 / Project introduction and usage
- `ARCHITECTURE.md` - 架构设计文档 / Architecture design document
- `RUNNING_GUIDE.md` - 详细运行指南 / Detailed running guide
- `REFACTORING_COMPARISON.md` - 重构前后对比 / Before/after comparison

### 📁 测试 / Testing
- `test_modules.py` - 模块验证测试 / Module verification tests

### 📁 旧版本（保留） / Legacy (Preserved)
- `datastructure_inspector.py` - 原始单文件版本 / Original single-file version

## 主要特性 / Main Features

✅ **可视化结构编辑器** - 树形界面构建数据结构
✅ **实时解析** - 边修改边解析二进制文件
✅ **参数绑定** - 使用 `$ref:fieldname` 动态引用字段值
✅ **变长数组** - 支持 `VariantDataStructure` 动态数组
✅ **十六进制查看器** - 字节级高亮显示
✅ **枚举支持** - 定义和使用枚举提升可读性
✅ **插件系统** - 通过插件扩展自定义数据类型
✅ **结构管理** - 保存/加载结构定义为JSON

## 架构优势 / Architecture Benefits

- 🏗️ **模块化设计** - 清晰的三层架构（Core/Model/GUI）
- 🧪 **高可测试性** - 核心逻辑独立于GUI
- 📦 **易于维护** - 每个文件专注单一功能
- 🔌 **可扩展性** - 插件系统支持自定义类型
- ♻️ **代码复用** - 核心引擎可独立使用

## 技术栈 / Tech Stack

- **Python 3.8+** - 编程语言 / Programming language
- **PySide6** - GUI框架 / GUI framework
- **Type Hints** - 类型注解 / Type annotations
- **Modular Architecture** - 模块化架构 / Modular design

## 对比原版 / Comparison with Original

| 指标 | 原版 | 模块化版本 |
|------|------|-----------|
| 文件数量 | 1个主文件 | 16个模块文件 |
| 可维护性 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 可测试性 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| 文档完整性 | ⭐ | ⭐⭐⭐⭐⭐ |
| 功能完整性 | ✅ 100% | ✅ 100% |

详细对比请查看 `REFACTORING_COMPARISON.md`

## 许可证 / License

MIT License

## 贡献 / Contributing

欢迎提交问题和改进建议！
Welcome to submit issues and suggestions!

---

**Note**: 原始版本 `datastructure_inspector.py` 已保留，可继续使用。
**Note**: The original `datastructure_inspector.py` is preserved and can still be used.
