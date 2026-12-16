# 02-tool-dispatch：加一个工具 = 加一个 handler，循环一个字不改

主文件：`agents/s02_tool_use.py`（全文 148 行）· 对照：`agents/s_full.py` 的 TOOL_HANDLERS（:577-601）与分派点（:689-693）

## 角色定位

s02 回答的问题是：agent 从"只会跑命令"到"会读写改文件"要改多少代码？答案是循环零改动。文件头把这层意思写成图（:8-16）：LLM 下游接的不再是一个 bash 函数，而是一张 `{tool_name: handler}` 的分派表；文档字符串里的 Key insight 更直接——"The loop didn't change at all. I just added tools."（:18）。README 的 s02 座右铭同义："Adding a tool means adding one handler"（:28）。本文件确立的 dispatch map 模式是整个系列的地基：s_full 把同一张表扩到 23 个条目（:577-601），s12 扩到 16 个（:535-552），分派语句本身从 s02 到 s12 一字未变。

## 内部结构

四层递进。底层是 `safe_path`（:40-44）：把模型给的相对路径 `(WORKDIR / p).resolve()` 后用 `is_relative_to(WORKDIR)` 验证，逃出工作区即抛 ValueError——这是对 s01 黑名单式的升级，从"拦坏命令"进化为"圈住可达范围"。第二层是四个工具函数：`run_bash`（:47-57，与 s01 逐字相同）、`run_read`（:60-68，支持 limit 截断并附"... (N more lines)"尾注）、`run_write`（:71-78，自动 `mkdir(parents=True)`）、`run_edit`（:81-90，先验证 `old_text not in content` 再 `replace(old_text, new_text, 1)` 只替换第一处）。第三层就是本篇主角，注释点明的 dispatch map（:93）：TOOL_HANDLERS 四个条目（:94-99），每个是 `lambda **kw: handler(...)` 形式的薄适配器，负责把模型传入的 kwargs 字典解包成函数参数。第四层 TOOLS（:101-110）是与 handler 一一对应的四个 JSON Schema 声明，告诉模型每个工具叫什么、吃什么参数。

## 外部连接

`agent_loop`（:113-129）与 s01 的 :67-87 逐行对照只改了一处：执行工具不再是硬编码的 `run_bash(block.input["command"])`，而是 `handler = TOOL_HANDLERS.get(block.name)` 加 `handler(**block.input)`（:125-126），查不到时回 `"Unknown tool: ..."` 字符串而非崩溃。这张表是系列里所有多工具 session 的同一插槽：s_full 里 TodoWrite、task（子代理）、spawn_teammate、send_message 等 19 个新条目（:582-600）全部以同样的 lambda 适配器挂进来；其 agent_loop 的分派点（:689-693）依然是最初这三行的形状，只是补了 try/except 兜底。反向连接也成立：TOOLS schema 是 dispatch map 的"模型侧镜像"，两边条目数必须同步——s12 中 TOOL_HANDLERS 16 条（:535-552）恰好对应 TOOLS 16 个 schema（:554-725），多一边少一边都是 bug。

## 数据流

单个 tool_use 的数据流：模型输出 `block.name`（如 "edit_file"）与 `block.input`（path/old_text/new_text）→ `TOOL_HANDLERS.get(block.name)` 查表得 lambda → lambda 把字典解包传给 run_edit → safe_path 先行校验路径边界 → 函数返回字符串结果（错误也编码为 "Error: ..." 字符串，:67/:77/:89）→ 结果连同 `tool_use_id` 包成 tool_result append 回 messages（:128-129）。设计上值得注意的分流：路径类错误在工具函数内部 try/except 转字符串，而 Unknown tool 在分派点处理（:126），两层防御保证了任何失败都以模型可读的文本回流，循环永不因工具异常中断。打印行 `print(f"> {block.name}: {output[:200]}")`（:127）是唯一可观测性通道——生产级的事件观测要等到 s12 的 EventBus。

## 设计决策

一、**表驱动取代 if-else**。若用 `if block.name == "bash": ... elif ...`，每加工具都要改循环体；查表后加工具 = 在字典加一行 lambda + 在 TOOLS 加一个 schema，两处都是纯增量。这就是"循环不变量"的工程含义：机制与能力解耦，机制稳定、能力可插拔。二、**lambda 适配层的参数翻译**。模型传的是 `**block.input`（kwargs 字典），各工具函数签名不同（run_read 有默认参数 limit，run_edit 要三个必选参），lambda 层吸收了这层差异（:96-98 的 `kw.get("limit")`、`kw["old_text"]`），让工具函数保持干净的 Python 签名。三、**read/write/edit 三件套是最小文件操作闭环**。read 给模型感知、write 给创建、edit 给精确修改——edit 选择"old_text 必须唯一命中并只替换第一处"（:87）而非行号 diff，因为模型对文件内容的记忆比对行号的记忆可靠得多。四、**safe_path 用异常而非返回错误串**（:43）：与工具函数的 try/except 配合，异常在函数边界统一转字符串，路径校验保持纯函数风格。弱点也明说：bash 工具完全绕过 safe_path（shell 里可以 `cat /etc/passwd`），防御只覆盖三个文件工具——真实 agent 需要进程级沙箱，这超出教学范围。

## 新人提示

读本篇先做一次三文件 diff：s01 :80-86、s02 :122-129、s_full :685-695，亲眼确认分派点三代同构，你就理解了"dispatch map 是稳定的架构缝"。动手实验：①仿照现有条目给 TOOL_HANDLERS 加一个 `glob` 工具（函数 + lambda + schema 三件套），跑通即掌握了本课的全部内容；②故意让模型调用不存在的工具名（把 schema 里名字改掉但表里不改），观察 Unknown tool 回流后模型的反应。两个细节别踩：lambda 里用 `kw["command"]` 的是必选参数、`kw.get("limit")` 的是可选参数，写反了前者该报错时静默传 None；`replace(..., 1)` 的计数 1（:87）是防 old_text 多处命中时误伤，去掉它试试就知道为什么留着。最后，s_full 表里那个 `"idle": lambda **kw: "Lead does not idle."`（:599）是彩蛋级样本——handler 甚至可以什么都不做只回一句话，dispatch map 对"伪工具"同样兼容，这为策略性占位（比如拒绝模型的不合理请求）提供了模式。
