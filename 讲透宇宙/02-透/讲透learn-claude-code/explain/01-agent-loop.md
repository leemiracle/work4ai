# 01-agent-loop：106 行装下一个 coding agent 的全部秘密

主文件：`agents/s01_agent_loop.py`（全文 106 行）· 配套：`README.md` 的 THE AGENT PATTERN 图（:5-21）

## 角色定位

s01 是整个 learn-claude-code 教学系列的起点，也是被刻意压缩到极限的"第一性"标本：一个工具（bash）加一个循环（`agent_loop`），就构成了 AI coding agent 的最小完备形态。README 给它的座右铭是"One loop & Bash is all you need"（:26）。它不负责安全、不负责规划、不负责上下文管理——这些在 s03-s12 逐层补上；它只负责让你亲眼看到：agent 不是魔法，是一个把工具结果喂回模型、直到模型自己喊停的 while 循环。理解了这 106 行，后面所有 session 都只是在这个骨架上加机制。

## 内部结构

文件分四块。第一块是模块文档字符串（:2-24），开篇即给出核心模式的伪代码 `while stop_reason == "tool_use"`（:7）与 User→LLM→Tool 的 ASCII 回路图（:12-19）——注意这是文档示例而非可执行代码。第二块是配置：SYSTEM 提示词注入当前工作目录并要求"Act, don't explain"（:40），TOOLS 数组只声明一个 bash 工具及其 JSON Schema（:42-50）。第三块是 `run_bash`（:53-63），安全与执行的合体：先过危险命令黑名单 `["rm -rf /", "sudo", "shutdown", "reboot", "> /dev/"]`（:54-56），再以 `shell=True` 同步执行、120 秒超时（:58-59），输出拼接 stdout+stderr 并截断到 50000 字符（:60-61）。第四块是主角 `agent_loop`（:67-87），其上是点题注释"a while loop that calls tools until the model stops"（:66）。

循环体逻辑极简：调 `client.messages.create`（:69-72）→ 把整段 assistant 回复 append 进 messages（:74）→ 检查 `response.stop_reason != "tool_use"` 则 return（:76-77）→ 否则遍历 content 中的 `tool_use` block（:80-81），逐个执行命令、以 `tool_use_id` 对应构造 `tool_result`（:85-86）→ 以 user 角色整批 append 回 messages（:87）→ 回到循环顶。

## 外部连接

依赖只有三个：`anthropic` SDK 的 `Anthropic` 客户端（:29、:37）、`dotenv` 加载环境变量（:32）、标准库 `subprocess`。模型与端点完全由环境驱动——`ANTHROPIC_BASE_URL` 存在时主动 pop 掉 `ANTHROPIC_AUTH_TOKEN`（:34-35），这是本仓为兼容第三方中转端点统一采用的凭据切换手法，s02 起每个文件原样复刻。对外部世界的唯一触点就是 bash 子进程；也因此它被	run 在哪个目录，它的"世界"就是哪个目录（SYSTEM 里锚定 `os.getcwd()`，:40）。在系列谱系中，s01 的 `agent_loop` 与 `run_bash` 被 s02 原样继承，只是工具从 1 个变 4 个。

## 数据流

一次完整对话的数据流：终端读入用户 query（:94）→ 追加为 `{"role": "user"}` 消息（:99）→ 进入 `agent_loop`。此后 messages 列表成为唯一状态载体，按 assistant turn（:74）与 tool_result 批次（:87）交替增长——注意 API 约定：工具结果必须以 user 角色回传，一个 assistant turn 里发起的多个 tool_use 在同一批 results 里按 `tool_use_id` 一一对应。循环退出时 messages 末尾必是一段不含 tool_use 的 assistant 文本，外层交互壳（:90-106）从中捞出 `hasattr(block, "text")` 的块打印（:101-105）。全程无任何落盘：进程退出，对话即蒸发——这是故意的，持久化留给 s07 的文件任务板。

一个容易误读的细节：全文件共三处 while。:7 在文档字符串里是伪代码；:68 是 agent_loop 主循环；:92 是 `__main__` 里的交互壳循环（读一行 query 跑一轮 agent_loop）。三处身份完全不同，grep 时别混。

## 设计决策

一、**退出权交给模型**。循环没有轮数上限、没有 token 预算，唯一退出条件是 `stop_reason != "tool_use"`（:76）。模型说"我不用工具了"，agent 就结束。这把终止判定统一进了模型决策面，简洁但有失控风险——s06 的压缩与 s_full 的 nag 机制就是生产层对这一设计的补丁。二、**同步阻塞执行**。`subprocess.run` 同步等待，命令没跑完循环不推进。教学上清晰（时序即代码序），代价是慢命令卡死整个 agent——s08 引入后台线程正是为此。三、**错误也走 tool_result**。危险命令拦截（:56）与超时（:63）都返回字符串而非抛异常，让模型读到"Error: ..."后自行调整策略。这是 agent 设计的关键惯例：工具层错误是模型的输入，不是宿主程序的崩溃。四、**黑名单是最弱的安全形态**。五个危险串的子串匹配极易绕过（`rm -rf /` 加引号即过），它演示的是"必须有防线"这个意识，真实防线在 s02 的 `safe_path` 与 s12 的 worktree 隔离里逐级出现。

## 新人提示

读这个文件的正确顺序：先看 :12-19 的图，再看 :67-87 的循环，最后才看 `run_bash`——主循环 20 行才是本体，工具只是可替换外设。动手实验建议：①把 TOOLS 里 bash 的 description 改成模糊描述，观察模型调用意愿的变化——工具描述就是模型的 API 文档；②在 :76 前打印 `response.stop_reason` 与 usage，直观看到 "end_turn"/"tool_use" 的交替；③故意让命令超时，验证模型收到 Error 字符串后的自我修正行为。避坑两条：messages 里 assistant content 是 SDK 对象直接 append（:74），不要手动序列化；tool_result 的 `tool_use_id` 必须与 block.id 严格对应（:85），错一个模型侧直接报 400。最后记住本文件的定位：它是后继十一个 session 的 diff 基线，任何时候看不懂 s_full 的膨胀，回来读这 106 行就能找回坐标。
