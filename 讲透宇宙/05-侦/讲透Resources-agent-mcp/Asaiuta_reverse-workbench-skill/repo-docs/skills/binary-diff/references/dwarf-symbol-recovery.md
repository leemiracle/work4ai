# DWARF 符号恢复 (DWARF Symbol Recovery)

> Linux/ELF 侧的符号来源链：从 DWARF 调试信息恢复函数名、类型、行号，用于 stripped binary 逆向、
> 符号迁移的源端、调试器开发、编译器验证。
> 本文件补全 `binary-diff/` 的符号来源路径——`binary-diff/` 专注"旧版符号→新版"的 LLM 迁移，
> 本文件覆盖"从二进制自身的 DWARF 段直接提取符号"这条更准确的路径。
> 内容吸收自 trailofbits/skills 的 `dwarf-expert`（CC-BY-SA-4.0），已本地化整合。

---

## 0. 何时用 DWARF 而非 LLM 迁移

| 场景 | 用什么 | 准确率 |
|------|--------|--------|
| 二进制自带 DWARF 段（未 strip 或 strip 后保留 .debug_*） | **本文件（DWARF 提取）** | 100%（ground truth） |
| 二进制完全 stripped，无 DWARF | `binary-diff/` LLM 迁移（需旧版符号） | ~85-95%（需抽检） |
| Windows PE + PDB | PDB 解析（dwarf 不适用） | 100% |
| 只有旧版符号、新版无符号无 DWARF | `binary-diff/` LLM 迁移 | — |

**优先级**：DWARF 提取 > PDB 解析 > LLM 迁移。有 DWARF 时不要用 LLM 迁移——DWARF 是编译器写入的 ground truth。

---

## 1. DWARF 是什么

DWARF 是 ELF/Mach-O 二进制的调试信息格式（v3/v4/v5 为主），存储在 `.debug_*` 段里：

| 段 | 内容 |
|----|------|
| `.debug_info` | DIE（Debugging Information Entry）树：函数、变量、类型 |
| `.debug_abbrev` | DIE 的缩写表 |
| `.debug_line` | 地址→源文件行号映射 |
| `.debug_str` | 字符串表（函数名、类型名） |
| `.debug_names` | v5 加速器表（按名查 DIE） |
| `.debug_addr` | v5 地址表 |
| `.debug_frame` | 栈帧展开信息 |

**关键 DIE 标签**：
- `DW_TAG_subprogram` — 函数（含名、地址、大小）
- `DW_TAG_variable` — 变量
- `DW_TAG_formal_parameter` — 函数参数
- `DW_TAG_base_type` / `DW_TAG_pointer_type` / `DW_TAG_structure_type` — 类型

---

## 2. 工具链

### 2.1 dwarfdump（首选，DWARF 专用）

两个实现可互换：
- **libdwarf 版**：命令名 `dwarfdump`
- **LLVM 版**：命令名 `llvm-dwarfdump`（功能更全，推荐）

```bash
# 确认用的是哪个实现
dwarfdump --version
llvm-dwarfdump --version
```

### 2.2 readelf（通用 ELF，DWARF 能力弱）

```bash
readelf --debug-dump [section]      # dump 指定 DWARF 段
readelf --debug-dump info           # dump .debug_info
readelf --dwarf-depth=N             # 不显示深度 ≥ N 的 DIE
readelf --dwarf-start=N             # 从偏移 N 开始显示 DIE
```

> DWARF 专用解析优先用 `dwarfdump`/`llvm-dwarfdump`，`readelf` 用于通用 ELF 信息。

---

## 3. 核心工作流

### 3.1 验证 DWARF 完整性（第一步）

```bash
# 结构验证：编译单元链、DIE 关系、地址范围
llvm-dwarfdump --verify ./binary

# 详细错误输出
llvm-dwarfdump --verify --error-display=full ./binary

# JSON 错误摘要（CI 集成用）
llvm-dwarfdump --verify --verify-json=errors.json ./binary

# 静默验证（退出码指示成功/失败）
llvm-dwarfdump --verify --quiet ./binary && echo "DWARF OK"
```

### 3.2 调试信息质量度量

```bash
# 输出单行 JSON 质量指标，用于跨编译器版本/优化级别对比
llvm-dwarfdump --statistics ./binary
```

用途：检测 debug info 质量回归、对比编译器版本、验证优化是否破坏调试信息。

### 3.3 dump 全部 DWARF 段

```bash
llvm-dwarfdump --all ./binary
# 或指定段（可多次）
llvm-dwarfdump --debug-info --debug-line ./binary
```

### 3.4 搜索 DIE 节点

```bash
# 精确名匹配（查加速器表，快，但不穷举）
llvm-dwarfdump --find=main ./binary

# 模式匹配（穷举所有 DIE，慢但全）
llvm-dwarfdump --name=parse ./binary
llvm-dwarfdump --name=parse --ignore-case ./binary
llvm-dwarfdump --name='parse.*' --regex ./binary

# 按地址查 DIE
llvm-dwarfdump --lookup=0x401234 ./binary

# 显示子节点（函数参数、局部变量）
llvm-dwarfdump --find=main --show-children ./binary
llvm-dwarfdump --find=main --show-children --recurse-depth=2 ./binary

# 显示父节点
llvm-dwarfdump --find=main --show-parents ./binary
```

### 3.5 复杂搜索（grep 管道）

```bash
# 找所有 float* 类型参数
llvm-dwarfdump ./binary | grep -B 5 "float \*" | grep "DW_TAG_formal_parameter"

# 步骤：dump → grep 过滤 → 取 DIE 地址 → --lookup 打印完整信息
```

---

## 4. 符号恢复实战场景

### 场景 A：stripped binary 但保留 DWARF（strip 但未 strip-debug）

```bash
# 确认有 DWARF 段
readelf -S ./binary | grep debug
# 有 .debug_info → 可恢复全部符号

# 提取所有函数名 + 地址
llvm-dwarfdump --debug-info ./binary | grep "DW_TAG_subprogram" -A2 | \
  grep -E "DW_AT_name|DW_AT_low_pc"

# 提取行号表（地址→源码行）
llvm-dwarfdump --debug-line ./binary
```

### 场景 B：符号迁移的源端（替代 LLM 迁移）

当 `binary-diff/` 要做"旧版符号→新版"，且旧版有 DWARF 时：

```bash
# 从旧版 DWARF 提取符号映射表（比 IDA 导出更准）
llvm-dwarfdump --debug-info ./old_binary | \
  python3 extract_symbols.py > old_symbols.yaml
```

这比"旧版加载到 IDA 导出伪代码再喂 LLM"准确得多——DWARF 是编译器写入的原始符号。

### 场景 C：验证 IDA/Ghidra 的符号恢复

```bash
# IDA 恢复的函数名 vs DWARF ground truth
llvm-dwarfdump --find=suspect_func --show-children ./binary
# 对比 IDA 里的参数名/类型，验证 IDA 是否猜对
```

### 场景 D：调试器/解析器开发验证

```bash
# 你写了 DWARF 解析器，用 llvm-dwarfdump --verify 验证输出
llvm-dwarfdump --verify --verify-json=result.json ./test_binary
python3 -c "import json; print(json.load(open('result.json')))"
```

---

## 5. Python 解析（pyelftools）

当 dwarfdump 管道搜索太复杂时，用 pyelftools 脚本化：

```python
from elftools.elf.elffile import ELFFile

with open('./binary', 'rb') as f:
    elf = ELFFile(f)
    if not elf.has_dwarf_info():
        print("无 DWARF 段")
        exit()

    dwarf = elf.get_dwarf_info()

    # 遍历所有编译单元
    for cu in dwarf.iter_CUs():
        for die in cu.iter_DIEs():
            if die.tag == 'DW_TAG_subprogram':
                name = die.attributes.get('DW_AT_name')
                low_pc = die.attributes.get('DW_AT_low_pc')
                if name and low_pc:
                    print(f"{name.value}: 0x{low_pc.value:x}")
```

### 常用 DWARF 库

| 库 | 语言 | 用途 |
|----|------|------|
| `libdwarf` | C/C++ | 底层接口，dwarfdump 的实现基础 |
| `pyelftools` | Python | 脚本化解析首选（也支持通用 ELF） |
| `gimli` | Rust | 高性能访问 |
| `debug/dwarf` | Go | 标准库内置 |
| `LibObjectFile` | .NET | 也支持 ELF/PE/COFF |

---

## 6. DWARF 版本要点

| 版本 | 要点 |
|------|------|
| v3 | 基础 DIE 树、.debug_info/.debug_line，最常见 |
| v4 | 增加 .debug_types（分离的类型单元） |
| v5 | 加速器表（.debug_names）、地址表（.debug_addr）、改进的行号表 |

**v5 加速器表**让 `--find` 查找更快（O(1) vs 穷举 O(n)）。v3/v4 的 `--find` 可能找不到，需 fallback 到 `--name`（穷举）。

---

## 7. 局限

- **完全 stripped（无 .debug_* 段）→ DWARF 无能为力**，走 `binary-diff/` LLM 迁移
- **DWARF v1/v2 不支持**（本文件覆盖 v3-v5）
- **Windows PE 不用 DWARF**（用 PDB）
- **优化可能丢失部分信息**（内联函数、优化掉的变量）——用 `--statistics` 检查质量
- **Mach-O 的 DWARF** 在单独的 dSYM 文件里，不在二进制本身

---

## 路由上下文

**上游**：`binary-diff/SKILL.md`（符号迁移任务）→ 先检查目标是否有 DWARF，有则走本文件，无则走 LLM 迁移
**同级**：`binary-diff/references/prompt-template.md`（LLM 迁移模板，DWARF 不可用时的 fallback）
**下游**：
- 提取的符号映射 → 喂给 IDA/Ghidra 批量命名
- 验证结果 → `field-journal` 记录

**致谢**：DWARF 解析工作流参考 trailofbits/skills `dwarf-expert`（CC-BY-SA-4.0），已本地化整合并补充符号迁移场景。
