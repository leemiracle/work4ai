# 08 · windowed 编辑器族：行号窗口、linter 闸门与三个 edit 变体

> 源码锚全部来自 `/usr-data/data2/repos/agent-repos/agent-projects/SWE-agent/tools/`，行号经 Read 逐一核实（2026-11-22）。

## 一、角色定位：SWE-agent 的"ACI 编辑器内核"

SWE-agent 论文的核心贡献叫 ACI（Agent-Computer Interface）——给模型一个比裸 bash 更好用的编辑界面。`tools/windowed/` 就是这个思想的落地内核：**用固定高度的"窗口"看文件、用行号定位、用受 linter 保护的编辑命令改文件**。围绕 `WindowedFile` 这一个 315 行的类长出整个家族：基础束 `windowed`（open/goto/scroll/create）+ 三个 `windowed_edit_*` 编辑变体（replace/linting/rewrite）+ `edit_anthropic`（OpenHands 风格单体编辑器）+ `filemap`（tree-sitter 骨架视图）。它们共享同一状态模型：`CURRENT_FILE`、`FIRST_LINE`、`WINDOW` 全存 registry（JSON 文件侧信道，本系列 09 篇），进程死了状态还在——这是"每条命令一个新进程"世界里做有状态编辑器的全部秘密。

## 二、内部结构：一核多层

**核心 `tools/windowed/lib/windowed_file.py`（315 行）**：`WindowedFile` 起于 windowed_file.py:53，共 17 个方法/属性。两个异常先定义：`FileNotOpened`（windowed_file.py:18）与 `TextNotFound`（windowed_file.py:22）——配合 `exit_on_exception` 开关实现"CLI 模式打错误退出、库模式抛异常"双态（`__init__` windowed_file.py:60-61 文档明说）。`__init__`（windowed_file.py:54）第一件事是 `registry.get_if_none(path, "CURRENT_FILE")`（windowed_file.py:80）：不传 path 就接着编辑上次打开的文件；随后写回 `registry["CURRENT_FILE"]`（windowed_file.py:100）。窗口参数 `window`/`overlap` 也从 registry 读（windowed_file.py:101-102），`offset_multiplier = 1/6`（windowed_file.py:112）决定 goto 时目标行落在窗口顶部往下 1/6 处。

属性层四个 property：`first_line` getter/setter（windowed_file.py:116/:120，setter 夹在 `[0, n_lines-window]` windowed_file.py:124 并写回 registry windowed_file.py:125）、`text`（windowed_file.py:127/:131，setter 覆盖前存 `_original_text` 供撤销）、`n_lines`（windowed_file.py:136）、`line_range`（windowed_file.py:140-148，保证恰好显示 window 行）。

**视图与编辑层**：`get_window_text`（windowed_file.py:150-175）是唯一渲染函数，三个布尔开关控制行号前缀、`[File: ... (N lines total)]` 状态行（windowed_file.py:164）、`(N more lines above/below)` 提示（windowed_file.py:167/:174）——这套输出格式就是 agent 眼中的文件世界。`set_window_text`（windowed_file.py:177-188）列表切片赋值替换窗口内行。`replace_in_window`（windowed_file.py:190-226）窗口内搜替，找不到按双态抛 `TextNotFound`（windowed_file.py:208-212）；`replace`（windowed_file.py:240-259）全文件搜替（replace_all 语义）；`find_all_occurrences`（windowed_file.py:228-238）辅助定位；`insert`（windowed_file.py:280-315）三分支：不传 line 追加文件尾（windowed_file.py:288-295）、负数插文件头（:296-303）、正数插指定行（:304-309）。`goto`（windowed_file.py:264-268）、`scroll`（windowed_file.py:270-274，按 `overlap` 行重叠防丢上下文）、`undo_edit`（windowed_file.py:276-278，一步撤销=写回 `_original_text`）。

**基础命令束 `tools/windowed/bin/`**：`open`（bin/open:8-42）无参数时重显当前文件（bin/open:9-16），行号越界自动夹取（bin/open:29-36），统一 1-based 转 0-based（bin/open:41）；`goto` 同做 1→0 转换（bin/goto:23-24）；`create` 自动建父目录（bin/create:12-13）、拒绝覆盖已有文件（bin/create:16-18）；`scroll_up` 就是 `wf.scroll(-wf.window)`（bin/scroll_up:9）；`_state` 把 `open_file`/`working_dir` 写进 `/root/state.json`（bin/_state:11-22），由 windowed/config.yaml:38 的 `state_command: "_state"` 挂进主循环。

## 三、外部连接：sys.path 注入与跨束依赖（scanner 盲区）

`windowed_file.py` 的开头是全仓最值得玩味的机关（**任务书点名"edit sys.path 注入甄别"**）：

```python
try:
    from sweagent import TOOLS_DIR
except ImportError:
    pass
else:
    import sys
    sys.path.append(str(TOOLS_DIR / "registry" / "lib"))
```

（windowed_file.py:6-13，随后 windowed_file.py:15 `from registry import registry`）。三个 `windowed_edit_*/bin/edit` 与 `flake8_utils.py` 全部复制了这个块（windowed_edit_replace/bin/edit:5-15、flake8_utils.py:11-21，且多注入 `TOOLS_DIR/windowed/lib`）。语义是**双环境引导**：宿主机跑测试时 `sweagent` 包可导入，把容器内的工具目录映射进 `sys.path`；容器里运行时 `sweagent` 不存在，ImportError 被吞，靠镜像内 PYTHONPATH 生效。静态 scanner 对"import 决定 import 路径"的运行时注入天然全盲——分析依赖必须人工跟这段 try/else。也因此三个 edit 变体对 `windowed/lib` 与 `registry/lib` 是**跨束编译依赖**：删掉 windowed 束，edit 变体全塌。

上游消费者：`sweagent/agent/agents.py:219` 定义同名 `RETRY_WITH_OUTPUT_TOKEN = "###SWE-AGENT-RETRY-WITH-OUTPUT###"`（工具侧在 windowed_edit_replace/bin/edit:20 与 insert:9）——工具打印此 token、retry agent 识别后带输出重试，是编辑工具与 250212 三臂 agent 间的私有协议（本系列 11 篇）。

## 四、数据流：一次 edit 的六道工序

以 `windowed_edit_replace`（`edit <search> <replace> [replace-all]`）为例，bin/edit:87-168 的 `main` 是完整流水线：

1. **开门检查**：`WindowedFile(exit_on_exception=False)` 捕 `FileNotOpened`（bin/edit:89-92）。
2. **等值短路**：search==replace 直接 `_NO_CHANGES_MADE_MSG` + token + exit 2（bin/edit:97-100）。
3. **pre-lint**：`flake8(wf.path)` 存编辑前错误（bin/edit:102）。flake8_utils.py:137-144 的 `flake8()` 只对 `.py` 生效（flake8_utils.py:139），命令从 registry `LINT_COMMAND` 取，默认 `flake8 --isolated --select=F821,F822,F831,E111,E112,E113,E999,E902`（flake8_utils.py:141）——只查未定义名/缩进/语法这类"编辑事故"，不管风格。
4. **窗口歧义闸**：非 replace_all 时窗口内 `count(search) > 1` 拒改并提示加上下文（bin/edit:105-110，exit 4）；执行 `replace_in_window`（bin/edit:111）。捕到 `TextNotFound` 则调 `find_all_occurrences` 给出"窗口外命中行号清单"（bin/edit:116-127，exit 3）——把失败变成导航信息。
5. **post-lint 差分**：核心在 flake8_utils.py 的 `format_flake8_output`（flake8_utils.py:92-134）：先 `_update_previous_errors`（flake8_utils.py:59-89）把旧错误行号按 `lines_added`（flake8_utils.py:77）平移，窗口内的旧错误剔除不过滤（flake8_utils.py:83-86）；再从新错误减掉平移后的旧错误（flake8_utils.py:124），并丢弃行号小于窗口起点的"阴影错误"（flake8_utils.py:125-127，注释承认是启发式）。
6. **失败回滚/成功展示**：有新错误→抓两版窗口文本、`undo_edit()` 回滚（bin/edit:153-155）、打 `_LINT_ERROR_TEMPLATE`（applied 长这样 vs 原来长这样对比 + "DO NOT re-run the same failed edit" bin/edit:58-76）+ exit 4；干净→成功消息（bin/edit:163-166）+ `wf.print_window()`（bin/edit:168）。

三个变体的差异全在"编辑语义"一步：**linting** 变体是行号区间替换 `edit <start>:<end>`，replacement_text 从 stdin 读到 `end_of_edit` 终止行为止（windowed_edit_linting/bin/edit:73-85），落到 `set_window_text(replacement_text, line_range=...)`（windowed_edit_linting/bin/edit:98）；**rewrite** 变体最激进，`edit <text>` 直接整窗重写（windowed_edit_rewrite/bin/edit:49）；**replace** 变体窗口内搜替。三者共享同一套 lint 闸门与消息模板——变体=同一安全壳换不同扳机。配置层也有痕迹：linting 的 config.yaml 带 `end_name: "end_of_edit"` 多行终止符声明，注释明说"Without function calling we should add back..."（windowed_edit_linting/config.yaml）——终止符是无 function calling 时代的多行参数 hack。

## 五、设计决策：五个关键取舍

1. **状态外置到 registry**：CURRENT_FILE/FIRST_LINE/WINDOW/OVERLAP/LINT_COMMAND 全走 JSON 侧信道（windowed_file.py:80/:100/:101-102），每条命令都是短命进程。代价是多一次文件 IO，换来崩溃恢复与命令级幂等。
2. **一步撤销**：`_original_text` 只在 text setter 更新（windowed_file.py:131-134），`undo_edit` 只能撤最近一次写——配合 lint 失败自动回滚（bin/edit:154）刚好够用。刻意做浅的历史栈。
3. **exit code 即错误分类**：replace 变体用 2/3/4 区分等值/未找到/歧义或 lint 失败（bin/edit:100/:127/:162），全都有 RETRY token 伴打——外层 retry agent 靠 token，人靠 exit code 排障。
4. **`edit_anthropic` 是另一条进化枝**：710 行单体 `str_replace_editor`（edit_anthropic/bin/str_replace_editor）把 Flake8Error（str_replace_editor:65）、Filemap（str_replace_editor:190）、WindowExpander（str_replace_editor:228，`_find_breakpoints` :240 能把窗口边界扩到语法块边）、EditTool（str_replace_editor:342）打包含圆。类 docstring 直言"The tool parameters are defined by Anthropic and are not editable"（str_replace_editor:343-346），docstring 注明抄自 OpenHands；编辑历史 `_file_history` 序列化进 registry（str_replace_editor:354-360）支持任意多次 `undo_edit`（str_replace_editor:632）；`validate_path`（str_replace_editor:404-426）的 exit 6/7/8/9 精确区分非绝对路径/不存在/create 撞已存在/目录只能 view。`_state_anthropic`（bin/_state_anthropic:10-19）只写 `working_dir` 不写 `open_file`——无窗口概念就不需要窗口状态。
5. **filemap 用另一套解释器**：`filemap`（tools/filemap/bin/filemap:1 的 shebang 是 `/root/miniconda3/bin/python`，与 web_browser 的 python3.11 不同）用 tree-sitter 查询抓 `function_definition body`（filemap:24-27），≥5 行的函数体整段折叠为 `... eliding lines X-Y ...`（filemap:33-38），行号 `{i+1:6d}` 右对齐（filemap:42）——给 agent 一张"文件地图"，与 windowed 的"文件窗口"互补。

## 六、新人提示

- **改 WindowedFile 先读 windowed_file.py:73-79 的内部约定注释**：全 0-based、`first_line` 取代旧 `current_line`——所有 bin 命令的 `-1` 转换为此存在，漏一处就差一行。
- **三个 edit 变体代码高度雷同但别互相拷**：消息模板已现细微漂移（rewrite 的 `_LINT_ERROR_TEMPLATE` 无空行分隔，replace 版有），再拷分歧更大。
- **lint 只对 .py 生效**（flake8_utils.py:139），非 Python 文件 pre/post lint 全空串，闸门形同虚设——多语言 benchmark 配编辑器时这道防线不存在（multilingual 束因此有独立处理，见 09 篇）。
- **测 sys.path 引导要看环境**：本机直接 `python bin/edit` 会 ImportError（无容器 PYTHONPATH），要么装 sweagent 包让 try/else 注入生效，要么 `PYTHONPATH=tools/windowed/lib:tools/registry/lib` 手工模拟。
- **undo 是单发的**：连续两次 `wf.text = ...` 后 `undo_edit()` 只回到第二次之前；自动化测试别指望多步回退。
- **窗口内多命中别急着换搜索串**：先想"要不要 goto 收窄窗口"，往往比加上下文更省 token。
