# 项目架构文档 / Architecture Documentation

## 架构图 / Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      Application Layer                       │
│                         main.py                              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       GUI Layer (src/gui/)                   │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ MainWindow   │  │ FieldTree    │  │ PropertyEditor│      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ ParsedTable  │  │ HexView      │  │ EnumEditor   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Model Layer (src/models/)                 │
├─────────────────────────────────────────────────────────────┤
│         FieldNode  ◄────────►  ParsedRow                     │
│         (Structure Tree)       (Parse Results)               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     Core Layer (src/core/)                   │
├─────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────┐         │
│  │         Type System (datatypes.py)              │         │
│  │  DataType ──┬── DataStructure                  │         │
│  │             ├── VariantDataStructure            │         │
│  │             ├── UInt32, UInt16, UInt8          │         │
│  │             ├── String, DataBlock               │         │
│  │             └── ... (13 built-in types)         │         │
│  └────────────────────────────────────────────────┘         │
│                          │                                    │
│  ┌────────────────────────────────────────────────┐         │
│  │    Parameter System (param_ref.py)             │         │
│  │  ParamRef ──► ParseContext ──► resolve()       │         │
│  └────────────────────────────────────────────────┘         │
│                          │                                    │
│  ┌────────────────────────────────────────────────┐         │
│  │     Type Registry (registry.py)                │         │
│  │  register_type() / build_datatype_from_node()  │         │
│  └────────────────────────────────────────────────┘         │
│                          │                                    │
│  ┌────────────────────────────────────────────────┐         │
│  │    Plugin System (plugin_loader.py)            │         │
│  │  load_plugins() / reload_plugins()             │         │
│  └────────────────────────────────────────────────┘         │
│                          │                                    │
│  ┌────────────────────────────────────────────────┐         │
│  │       Parser Engine (parser.py)                │         │
│  │  parse_with_offsets() + enum support           │         │
│  └────────────────────────────────────────────────┘         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   Plugin Files    │
                    │   (plugins/*.py)  │
                    └──────────────────┘
```

## 数据流 / Data Flow

### 1. 加载结构定义 / Load Structure Definition
```
User Action (Load JSON)
    │
    ▼
GUI (MainWindow.act_load)
    │
    ▼
Model (FieldNode.from_schema_node)
    │
    ▼
GUI Update (FieldTree.refresh)
```

### 2. 打开二进制文件 / Open Binary File
```
User Action (Open File)
    │
    ▼
GUI (MainWindow.act_open)
    │
    ▼
Read Binary Data
    │
    ▼
Trigger Reparse
```

### 3. 解析过程 / Parsing Process
```
Structure Changed / File Opened
    │
    ▼
compile_root_structure (helpers.py)
    │
    ├─► Create DataType instances from FieldNodes
    │
    ▼
parse_with_offsets (parser.py)
    │
    ├─► ParseContext (track field values)
    ├─► resolve_params (resolve $ref:path)
    ├─► DataType.read_from_io (parse bytes)
    └─► Apply enum decorations
    │
    ▼
Return (ParsedRow list, exported dict)
    │
    ▼
Update GUI
    ├─► ParsedTable (show rows)
    ├─► JSON Preview (show dict)
    └─► HexView (highlight bytes)
```

### 4. 插件加载 / Plugin Loading
```
Application Start / Manual Reload
    │
    ▼
load_plugins (plugin_loader.py)
    │
    ├─► Scan plugins/ directory
    ├─► Import Python modules
    ├─► Look for register(api) function
    ├─► Look for PLUGIN_TYPES list
    ├─► Auto-discover DataType subclasses
    │
    ▼
register_type (registry.py)
    │
    ▼
Update TYPE_REGISTRY
    │
    ▼
Refresh PropertyEditor type choices
```

## 依赖关系 / Dependencies

```
main.py
  └─► src.gui.MainWindow

src.gui.MainWindow
  ├─► src.gui.FieldTree
  ├─► src.gui.PropertyEditor
  ├─► src.gui.ParsedTable
  ├─► src.gui.HexView
  ├─► src.gui.EnumEditorDialog
  ├─► src.models.FieldNode
  ├─► src.core.parser
  └─► src.core.plugin_loader

src.gui.FieldTree
  ├─► src.models.FieldNode
  └─► src.core.param_ref

src.gui.PropertyEditor
  ├─► src.models.FieldNode
  ├─► src.core.registry (TYPE_REGISTRY)
  └─► src.core.param_ref

src.core.parser
  ├─► src.core.datatypes
  ├─► src.core.param_ref
  └─► src.models.ParsedRow

src.core.datatypes
  ├─► src.core.param_ref (ParamRef)
  └─► src.core.registry (clone_structure)

src.core.registry
  ├─► src.core.datatypes
  └─► src.core.param_ref

src.core.plugin_loader
  └─► src.core.registry
```

## 扩展点 / Extension Points

### 1. 自定义数据类型 / Custom Data Types
- 位置：`plugins/*.py`
- 继承：`DataType`
- 方法：实现 `read_from_io()`, `represent()`, `export()`

### 2. 自定义GUI组件 / Custom GUI Components
- 位置：`src/gui/`
- 基类：`QtWidgets.*`
- 集成：修改 `MainWindow` 布局

### 3. 自定义解析逻辑 / Custom Parse Logic
- 位置：`src/core/parser.py`
- 修改：`parse_with_offsets()` 函数
- 扩展：添加新的装饰器或后处理

## 设计原则 / Design Principles

1. **单一职责原则 (SRP)**
   - 每个模块专注一个功能领域

2. **开闭原则 (OCP)**
   - 通过插件系统对扩展开放
   - 对修改封闭（核心代码稳定）

3. **依赖倒置原则 (DIP)**
   - GUI依赖抽象的Model和Core
   - 不是直接依赖具体实现

4. **接口隔离原则 (ISP)**
   - 通过`__init__.py`明确暴露必要接口
   - 内部实现细节隐藏

5. **迪米特法则 (LoD)**
   - 模块间通过明确定义的接口通信
   - 减少模块间的耦合
