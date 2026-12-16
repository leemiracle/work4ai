# 11 · Python 移植层全景：src/ 的 29 桩镜像与 parity 治理

## 角色定位

`src/` 是 claw-code 仓里的 **Claude Code TypeScript 源快照移植工作区**，与 Rust 产品线（rust/crates/）严格隔离。src/AGENTS.md 开篇钉死身份："This is a **porting workspace**, not production code. Nothing here is imported by, built with, or shipped in the Rust product"——Python 树存在的唯一目的是**镜像并对齐（mirror and track parity）Claude Code 的 TS 源码**。它不是可运行的产品：38 个顶层 .py 文件 + 31 个目录里绝大部分是占位桩与治理工具，"活代码"只有 parity 审计、manifest 生成、query 引擎路由几个治理脚本。

结构分三层：**治理层**（parity_audit.py / port_manifest.py / tasks.py / main.py——测镜像完整度的工具链）、**镜像层**（29 个 TS 子系统占位包 + 一批 TS 命名对齐的顶层薄壳）、**数据层**（reference_data/ 快照 JSON）。仓根 PARITY.md 是 parity 体系的正典文档，被 rust/scripts/run_mock_parity_diff.py 消费（PARITY.md 开头自述），记录 9 lane 合并、9 crates、48,599 行 Rust 等里程碑。

## 内部结构

**占位桩机制是本层的骨架**。`_archive_helper.py` 只有 17 行：`load_archive_metadata(package_name)`（src/_archive_helper.py:9-17）读 `reference_data/subsystems/{package_name}.json`。29 个桩包的 `__init__.py` 是同一模板（以 utils 为例，src/utils/__init__.py）：L1 文档串、L5 `from src._archive_helper import load_archive_metadata`、L7 `_SNAPSHOT = load_archive_metadata("utils")`、L9-12 抽出四个常量 **ARCHIVE_NAME / MODULE_COUNT / SAMPLE_FILES / PORTING_NOTE**、L14 `__all__` 收口。注意 L7 是**导入期副作用**——`import src.utils` 的瞬间就读盘解析 JSON，导入即装载。

29 个子系统的体量分布（读自 reference_data/subsystems/*.json）：**utils 564 个归档模块居首，components 389 次之**，services 130、hooks 104、bridge 31、constants 21、skills 20、cli 19，其余均在 20 以下。合计 **1372 个 TS 模块引用**。SAMPLE_FILES 给的是 TS 原路径（utils.json 如 `utils/CircularBuffer.ts`、`utils/Cursor.ts`），每个桩自带"我镜像的是谁"的指针。

**命名对齐薄壳**。顶层一批 .py 文件刻意保留 TS 原名：`QueryEngine.py`、`costHook.py`、`dialogLaunchers.py`、`interactiveHelpers.py`、`projectOnboardingState.py`、`replLauncher.py`（camelCase 原样），与 snake_case 的 `query_engine.py`、`cost_tracker.py`、`session_store.py` 并存。映射的权威表在 parity_audit.py 的 `ARCHIVE_ROOT_FILES`（src/parity_audit.py:13 起）：`QueryEngine.ts → QueryEngine.py`、`Task.ts → task.py`、`Tool.ts → Tool.py`、`commands.ts → commands.py`、`cost-tracker.ts → cost_tracker.py`、`costHook.ts → costHook.py`、`dialogLaunchers.tsx → dialogLaunchers.py`、`main.tsx → main.py`……每对都是 TS 文件名→Python 文件名的逐字对齐。`QueryEngine.py` 的内容印证"薄壳"定位：整个文件只是 `class QueryEngineRuntime(QueryEnginePort)`（src/QueryEngine.py:7）把 `PortRuntime().route_prompt` 的匹配结果渲染成 markdown 列表（L8-15）；协议本体 `QueryEnginePort` 定义在 snake_case 的 src/query_engine.py:36（同文件还有 `QueryEngineConfig` L16、`TurnResult` L25）。

**治理工具链**。`parity_audit.py` 锚定三个路径：`ARCHIVE_ROOT = parent/'archive'/'claude_code_ts_snapshot'/src`（src/parity_audit.py:8）与两个参考快照 `commands_snapshot.json`/`tools_snapshot.json`（L10-11）；`port_manifest.py` 的 `PortManifest`（src/port_manifest.py:12-16，dataclass：src_root/total_python_files/top_level_modules）配 `build_port_manifest`（L30）与 `to_markdown`（L18）产清单报告；`models.py` 的 `Subsystem`（src/models.py:7-11：name/path/file_count/notes 四字段）是共享数据模型。运行时侧 `runtime.py` 提供 `RoutedMatch`（src/runtime.py:17）、`PortRuntime`（L89，方法 `route_prompt` L90、`bootstrap_session` L136、`run_turn_loop` L181）——一个把 prompt 路由到镜像命令/工具的迷你引擎。`main.py`（src/main.py）是 argparse 总入口，一口气引入 16 个本地模块（bootstrap_graph/command_graph/commands/direct_modes/parity_audit/permissions/port_manifest/query_engine/remote_runtime/runtime/session_store/setup/tool_pool/tools，main.py:5-20）。

**移植任务账本**。`tasks.py` 的 `default_tasks()`（src/tasks.py:6-11）立了三件事：`root-module-parity`（镜像快照的根模块面）、`directory-parity`（顶层子系统名镜像成 Python 包）、`parity-audit`（持续对本地归档测 parity）——整个 src/ 树就是按这三条任务长出来的。

## 外部连接

- **Rust 侧唯一正式挂点**：仓根 PARITY.md 被 rust/scripts/run_mock_parity_diff.py 消费——但那是读 markdown 报告，不是 import Python；src/ 与 rust/crates/ 无任何构建级连接（AGENTS.md 明文保证）。
- **归档快照（悬空）**：parity_audit.py:8 指向 `../archive/claude_code_ts_snapshot/src`，但**仓库当前没有 archive/ 目录**——ARCHIVE_ROOT 是悬空引用，审计脚本一旦走到读该路径的分支会失败；能工作的只有 reference_data/ 下的快照 JSON（subsystems/*.json 与 archive_surface_snapshot.json）。归档本体大概率在 .gitignore 之外或从未入库。
- **TS 原仓（概念上游）**：29 个桩的 SAMPLE_FILES 与 ARCHIVE_ROOT_FILES 表共同构成对 Claude Code TS 源的完整指针网，但指针的终点（archive/）不在仓内。
- **内部依赖**：29 桩只依赖 _archive_helper（`from src._archive_helper import ...`，注意是 `src.` 绝对前缀——**必须以仓根为工作目录导入**，直接 `python -m utils` 会 ImportError）；治理脚本互相引用（main→parity_audit/port_manifest、tasks→task、QueryEngine→query_engine+runtime）。

## 数据流

移植治理的循环：

1. **快照固化**：TS 源的状态被压进 reference_data/subsystems/{pkg}.json（archive_name/module_count/sample_files 三键）——utils.json 即 `('utils', 564, ['utils/CircularBuffer.ts', ...])`。
2. **桩声明**：每包 __init__.py 导入期读快照、暴露四常量——任何人 `import src.utils` 都能立刻看到"这个包镜像 564 个模块"。
3. **manifest 生成**：`build_port_manifest`（port_manifest.py:30）扫 src/ 产 PortManifest，`to_markdown` 出人读报告。
4. **parity 审计**：`run_parity_audit`（main.py:15 引入）对照 ARCHIVE_ROOT_FILES 映射表与 commands/tools 快照，量当前 Python 面与 TS 面的差距。
5. **任务推进**：default_tasks 三任务定义完成态；PARITY.md 汇总 Rust 侧里程碑。
6. **查询演示**：QueryEngineRuntime.route（QueryEngine.py:8-15）→ PortRuntime.route_prompt（runtime.py:90）→ RoutedMatch 列表 → markdown 渲染——一条"用 Python 薄壳演示 TS 概念路由"的最小闭环。

## 设计决策

- **桩而非移植**：29 个子系统 1372 个模块全部用四常量占位而非逐个翻译——工作量锚定在"结构对齐+可审计"，不假装功能对等。PORTING_NOTE 的措辞（"Python placeholder package ... with N archived module references"）把"这是占位"写进运行时可见的字符串。
- **导入期装载数据**（_archive_helper 调用无缓存无惰性）：刻意让"import 即校验"——快照 JSON 缺失或损坏会在导入第一时间爆露，桩包不可能静默漂移。代价是任何桩的导入都有 IO。
- **命名双轨制**：TS 名保真的 camelCase 壳（QueryEngine.py）与 Python 习惯的 snake_case 本体（query_engine.py）**成对存在**——壳负责"与 TS 快照逐字对齐可对账"，本体负责"Python 侧真正的协议与实现"。parity_audit 的映射表是两轨间的官方翻译。
- **native_ts 包名 vs native-ts 归档名的拼写不一致**：Python 包名是下划线 `native_ts`，而其快照的 archive_name 字段是连字符 `native-ts`（native_ts/__init__.py 读 native_ts.json 后 ARCHIVE_NAME="native-ts"）——四常量里的名字与包目录名不一致，做自动化对账时要按 JSON 键而非目录名归一。
- **隔离铁律**：AGENTS.md 用否定句式列了三条红线（not imported by / not built with / not shipped in），把"移植区不得渗入产品"写成贡献者契约——这与 Rust workspace 的 9-crate 治理（PARITY.md）互为表里。

## 新人提示

- **src/task.py 是破损的自引用壳**：src/task.py:3 写着 `from .task import PortingTask`，但 `src/task/` 子包不存在、`.task` 解析回 task.py 自身、全树无一处定义 PortingTask——运行时 `import src.task` 必然 ImportError（部分初始化循环）。tasks.py:3 同样从 `.task` 导入，连带 default_tasks 不可用。这是移植区已知断点：这两个文件只能静态读，别 import。
- **`from src._archive_helper import ...` 决定运行姿势**：桩包必须以仓根为 cwd、以 `src` 为包前缀导入（`python -m src.parity_audit` 而非 `cd src && python -m parity_audit`）。
- **archive/ 不在仓里**：parity_audit.py:8 的 ARCHIVE_ROOT 悬空，跑审计前先确认快照实际存在的是 reference_data/ 那份；见到 KeyError/FileNotFoundError 先查路径而非查逻辑。
- 判断某个 .py 是壳还是本体，看两处：文件头 docstring 是否自称 placeholder、以及 parity_audit.py:13 起的映射表里它是 TS 名对齐轨还是 snake_case 轨。
- 29 桩的 MODULE_COUNT 总和 1372 与各包 JSON 是唯一权威口径；README 或文档里的旧数字若与 JSON 冲突，以 JSON 为准（它们是导入期被实际消费的数据）。
