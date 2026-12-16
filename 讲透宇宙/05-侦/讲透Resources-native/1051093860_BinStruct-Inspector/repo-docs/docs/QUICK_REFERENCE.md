# 快速参考卡 / Quick Reference Card

## 🚀 立即开始 / Get Started

```bash
# 1. 克隆或进入项目目录
cd Tools/

# 2. 运行程序 (自动安装依赖)
run.bat          # Windows
./run.sh         # Linux/Mac

# 或手动运行
python main.py
```

## 📁 项目结构速查 / Structure Quick Look

```
Tools/
├─ main.py              🎯 入口 / Entry point
├─ test_modules.py      🧪 测试 / Tests
├─ requirements.txt     📦 依赖 / Dependencies
├─ run.bat / run.sh     ▶️  启动 / Launchers
│
├─ src/                 📂 源代码 / Source code
│  ├─ core/            ⚙️  核心引擎 / Core engine (无GUI)
│  ├─ models/          📊 数据模型 / Data models
│  └─ gui/             🖥️  界面组件 / GUI components
│
├─ plugins/             🔌 插件 / Plugins
│
└─ docs (*.md)          📚 文档 / Documentation
```

## 🎯 快速导航 / Quick Navigation

| 我想... | 打开文件 |
|---------|---------|
| 运行程序 | `run.bat` 或 `main.py` |
| 了解项目 | `README.md` |
| 查看架构 | `ARCHITECTURE.md` |
| 运行测试 | `test_modules.py` |
| 添加插件 | `plugins/` |
| 修改数据类型 | `src/core/datatypes.py` |
| 修改界面 | `src/gui/*.py` |

## 🔧 常用命令 / Common Commands

```bash
# 安装依赖
pip install -r requirements.txt

# 运行程序
python main.py

# 运行测试
python test_modules.py

# 查看类型
python -c "from src.core import TYPE_REGISTRY; print(list(TYPE_REGISTRY.keys()))"
```

## 📝 内置数据类型 / Built-in Types

| 类型 | 说明 | 大小 |
|------|------|------|
| `UInt8/16/32` | 无符号整数 | 1/2/4 bytes |
| `SInt8/16/32` | 有符号整数 | 1/2/4 bytes |
| `Float32` | 浮点数 | 4 bytes |
| `VariantInt` | 变长整数 | 1 or 3 bytes |
| `String` | UTF-16字符串 | 变长 |
| `DataBlock` | 二进制数据块 | 变长 |
| `Padding` | 填充 | 固定 |
| `Time` | 时间戳 | 7 bytes |
| `DataStructure` | 结构体 | - |
| `VariantDataStructure` | 动态数组 | - |

## 🔌 创建插件 / Create Plugin

```python
# plugins/my_type.py
class MyType:
    def __init__(self, *params):
        self._params = list(params)
        self._name = ""
        self._value = b""
    
    def read_from_io(self, reader, param_values=None):
        self._value = reader.read(4)  # 读取4字节
    
    def represent(self) -> str:
        return f"MyType: {len(self._value)} bytes"
    
    def export(self):
        return self._value

# 可选：显式注册
def register(api):
    api.register('MyType', MyType)
```

## 📖 参数引用 / Parameter Reference

```json
{
  "nodes": [
    {"name": "count", "type": "UInt32", "params": []},
    {"name": "items", "type": "VariantDataStructure", 
     "params": ["$ref:count"]}
  ]
}
```

`$ref:fieldname` 引用其他字段的值

## 🎨 GUI快捷键 / GUI Shortcuts

| 操作 | 快捷键 |
|------|--------|
| 打开文件 | `Ctrl+O` |
| 保存结构 | `Ctrl+S` |
| 加载结构 | `Ctrl+L` |
| 右键菜单 | 右键点击树节点 |
| 拖拽排序 | 拖动树节点 |

## 🏗️ 架构速查 / Architecture Quick View

```
用户交互 → GUI组件 → 数据模型 → 核心引擎
         ↓
    main_window.py
         ↓
    field_tree.py
         ↓
    field_node.py
         ↓
    datatypes.py → parser.py → 二进制数据
```

## 📊 模块依赖 / Module Dependencies

```
main.py
  └─ gui.MainWindow
       ├─ models.FieldNode
       └─ core.parser
            ├─ core.datatypes
            ├─ core.param_ref
            └─ core.registry
```

## 🐛 调试技巧 / Debugging Tips

```python
# 1. 测试核心功能（无GUI）
from src.core import UInt32, DataStructure
from io import BytesIO

ds = DataStructure()
field = UInt32()
field.name = "test"
ds.append_data(field)

data = BytesIO(b'\x01\x02\x03\x04')
ds.read_from_io(data)
print(ds.export())  # {'test': 67305985}

# 2. 查看注册的类型
from src.core import TYPE_REGISTRY
print(list(TYPE_REGISTRY.keys()))

# 3. 测试插件加载
from src.core import load_plugins
loaded = load_plugins()
print(f"Loaded {len(loaded)} plugins")

# 4. 打印解析结果
from src.core import parse_with_offsets
rows, obj = parse_with_offsets(ds, data)
for row in rows:
    print(f"{row.path}: {row.value_str}")
```

## ⚡ 性能提示 / Performance Tips

- ✅ 大文件 (>100MB): 考虑分块解析
- ✅ 复杂结构: 使用参数引用减少重复
- ✅ 插件开发: 避免在 `read_from_io` 中执行重操作
- ✅ 十六进制视图: 超过200KB会自动禁用高亮

## 🆘 常见问题 / FAQ

**Q: 如何切换到原版？**
A: 运行 `python datastructure_inspector.py`

**Q: 插件不生效？**
A: 检查 plugins/ 目录，或使用 Plugins → Reload Plugins

**Q: 导入错误？**
A: 确保已安装 PySide6: `pip install PySide6`

**Q: 如何添加新数据类型？**
A: 在 `plugins/` 创建 .py 文件，参考上面的插件示例

**Q: 能否只使用核心解析功能？**
A: 可以！只需导入 `from src.core import *`

## 📞 获取帮助 / Get Help

- 📖 完整文档: `README.md`
- 🏗️ 架构说明: `ARCHITECTURE.md`
- 🔄 对比分析: `REFACTORING_COMPARISON.md`
- 📝 更新日志: `CHANGELOG.md`
- 🎯 项目总结: `REFACTORING_SUMMARY.md`

## 📈 版本信息 / Version Info

```
原版 (Original): v1.05 - 单文件版本
模块化版 (Modular): v2.0.0 - 当前版本
```

---

**提示**: 本快速参考卡涵盖最常用的功能。详细信息请查看完整文档。
**Tip**: This quick reference covers the most common features. See full documentation for details.
