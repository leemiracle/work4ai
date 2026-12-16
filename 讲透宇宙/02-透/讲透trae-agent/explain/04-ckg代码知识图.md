# 04 · CKG 代码知识图——给 agent 的本地代码检索引擎

## 角色定位

CKGTool（`trae_agent/tools/ckg_tool.py:14`）是 trae_agent 工具箱里的"代码导航员"：模型给出标识符和目标代码库路径，它返回带 `文件:起止行` 锚点的定义体全文。命令集只有三条（`ckg_tool.py:11`）：`search_function`、`search_class`、`search_class_method`。注册名 `ckg`（`trae_agent/tools/__init__.py:33`），与 bash、编辑器工具平级。差异化价值是**结构感知**：靠 tree-sitter AST 而非文本匹配，能区分同名符号是模块级函数还是类方法（按 `parent_class` 空否过滤，`ckg_database.py:666-692`），输出直接带函数体。工具自述坦白 "The CKG is not completely accurate"（`ckg_tool.py:47`）——全文最诚实的一句，后文展开它不精确在哪。

## 内部结构

三层分工：`ckg_tool.py`（224 行）是 Tool 门面——参数校验、命令分发（match 语句 `ckg_tool.py:119-133`）、结果格式化与截断；`ckg/ckg_database.py`（722 行）是引擎——快照哈希、sqlite 建库、六语言 AST 遍历、查询；`ckg/base.py` 是数据模型——`FunctionEntry`（`base.py:10`，含 parent_function/parent_class 可空字段）与 `ClassEntry`（`base.py:25`，含 fields/methods 摘要）两个 dataclass，外加 `extension_to_language` 映射表（`base.py:40`，13 种扩展名→6 种语言，注意 `.h` 映射到 `c` 而非 `cpp`，`base.py:49`）。

引擎内部按语言各有一个 `_recursive_visit_*` 访问器：Python（`ckg_database.py:205`）、Java（`:279`）、C++（`:334`）、C（`:399`）、TypeScript（`:425`）、JavaScript（`:479`）。结果落进 sqlite 两张表 `functions`/`classes`（`SQL_LIST`，`ckg_database.py:122-145`；functions 表的 `parent_function`/`parent_class` 两列是函数 vs 方法的判定基础）。库文件按快照哈希分库：`get_ckg_database_path`（`:31`）把 `<hash>.db` 放在 `~/.trae-agent/ckg/` 下（`CKG_DATABASE_PATH` = `LOCAL_STORAGE_PATH / "ckg"`，`:18`；`LOCAL_STORAGE_PATH` 定义于 `trae_agent/utils/constants.py:6`）。

## 外部连接

上游是 `trae_agent/agent/base_agent.py`：agent 初始化时调用 `clear_older_ckg()`（`base_agent.py:81`）做过期清扫——一周过期（`CKG_DATABASE_EXPIRY_TIME = 60*60*24*7`，`ckg_database.py:20`）的 `.db` 直接 unlink（`:107-119`）。工具层横向依赖两处：从 `run.py` 借 `MAX_RESPONSE_LEN = 16000`（`trae_agent/tools/run.py:18`）做输出截断；从 `tools/base.py` 继承 Tool 抽象基类。解析层依赖 `tree_sitter_languages.get_parser`（`ckg_database.py:13`），按语言懒加载 parser（`:538-555`）——只用 Python 的仓库不为 Java 付初始化成本。

## 数据流

首次查询某 codebase：`execute()` 校验路径（`ckg_tool.py:102-112`）→ 查进程内缓存 `self._ckg_databases: dict[Path, CKGDatabase]`（`:114-117`）→ miss 则构造 `CKGDatabase`。构造时先算当前快照哈希（`ckg_database.py:172`），与 `storage_info.json`（`:19`）记录的旧哈希比对：相同则直接复用旧库（`:173-175`）；不同则删旧库、按新哈希建库并回写 storage_info（`:176-185`），随后 `_construct_ckg()` 全量重建（`:534-574`）：glob 遍历、跳隐藏文件（文件名以 `.` 开头或路径含 `"/."`，`:541-545`）、按扩展名取语言、parse 后进对应 visitor 递归插入。查询路径很薄：`query_function` 一条 `WHERE name = ?` SQL（`:660-663`），Python 侧按 `parent_class` 空否分拣 function/class_method（`:666-692`）；`query_class` 同构（`:695-722`）。门面最后把 entries 格式化成 `1. 路径:起行-止行` 列表（`ckg_tool.py:149`），超 16000 字符截断并报 `<response clipped> N more entries not shown`（`:155-160`）。

## 设计决策

**快照哈希双指纹**是核心决策：git 仓 `git status --porcelain` 为空 → `git-clean-<commit>`（`ckg_database.py:72`）；有未提交改动 → `git-dirty-<commit>-<md5前8>`（`:75-76`）；非 git 仓退化为全量文件 name+mtime+size 的 md5（`:83-94`）。干净树零重建成本，改一个文件只让 dirty 后缀变化；但 md5 只取前 8 位十六进制（32 bit），大仓 porcelain 输出有碰撞面。源码自认三条已知缺陷（`ckg_database.py:23-28`）：①已索引仓库的子目录会被重复再建一份库；②重建是全量粒度而非按改动文件增量；③JS/TS 的匿名函数、箭头函数根本不进 AST 提取。另一处代差：`ckg_tool.py:20-27` 注释还写着缓存值是 `sqlite3.Connection`，实现早已改为缓存 `CKGDatabase` 对象——读代码别信注释信类型标注。Python visitor 里有一处精巧判定：函数同时处于 class 与外层函数内时，用外层函数行号是否落在类体行号区间区分"类方法"与"嵌套函数"（`ckg_database.py:223-235`）。性能上 `_insert_entry` 每条记录 commit 一次（`:594`），大仓建库偏慢但崩了不丢半张表。

## 新人提示

- 调试先看 `~/.trae-agent/ckg/storage_info.json`，它记录每个 codebase 路径当前用的哈希；删掉对应 `.db` 即可强制重建。
- "查不到"不一定是 bug：JS/TS 匿名/箭头函数（`:23-28`）、隐藏目录文件（`:541-545`）、未知扩展名（`:548-549`）都不会入库；同名方法会被 `search_function` 过滤掉（`parent_class` 非空），要查方法必须走 `search_class_method`。
- 想加新语言：在 `extension_to_language`（`ckg/base.py:40`）加扩展名映射，写一个 `_recursive_visit_x`，再到 `_construct_ckg` 的 match（`ckg_database.py:560-574`）挂分支即可，三步缺一不可。
- `print_body` 参数默认 true（`ckg_tool.py:100`），只想要位置不想灌上下文时记得显式传 false。
- `clear_older_ckg` 只在 agent 启动时执行一次（`base_agent.py:81`），长驻进程里过期库不会被自动清。
