# explain-05 · 状态三件套：memory.py / monitoring.py / serialization.py

> huggingface/smolagents v1.27.0.dev0 · src/smolagents/ · 行号锚 Read/Grep 核实 2026-11-17

## 一、角色定位

agent 循环本体在 agents.py，循环中的一切可观测状态在这三个文件落地：**memory.py 是时间轴账本**（每步记成 MemoryStep，回答「发生了什么」）；**monitoring.py 是计量仪表**（每步耗时、token 消耗与 rich 渲染，管「代价与展示」）；**serialization.py 是边界哨兵**（状态出进程进远程 executor 时决定什么能带、什么格式）。三者都不含决策逻辑，只记录、计量与搬运。

## 二、内部结构

**memory.py（317 行，九个类）**。基座是 ToolCall（memory.py:25，name/arguments/id）与抽象基类 MemoryStep（:42，定义 dict() 与 to_messages() 双出口）。ActionStep（:51）最重，13 字段（tool_calls/observations/token_usage 等）承载一轮调用的完整切片；另有 PlanningStep（:154）/TaskStep（:187）/SystemPromptStep（:200）/FinalAnswerStep（:210）四种轻量步骤。容器 AgentMemory（:214）提供 reset（:232）/get_succinct_steps（:236，剔除 model_input_messages）/replay（:248）/return_full_code（:273）。CallbackRegistry（:280）按步骤类型注册回调；callback()（:300）沿 `__mro__` 查找、按 signature 参数数分新旧回调（:314-316）。

**monitoring.py（274 行）**。TokenUsage（monitoring.py:37）total_tokens 由 `__post_init__` 计算（:46）；Timing（:58）duration 是惰性 property（:66）；Monitor（:81）核心 update_metrics（:100）累加步时与 token；LogLevel（:120）是 IntEnum（OFF=-1 至 DEBUG=2）；AgentLogger（:130）包装 rich Console，log()（:138）用 `level <= self.level` 整数比较做门禁，派生 log_markdown/log_task 等方法（:152-:220）。

**serialization.py（515 行，两个真类）**。SerializationError（serialization.py:39）与 SafeSerializer（:45）。to_json_safe（:75）先走基础类型快速通道（:88-108），再用 `{"__type__": ...}` 标记处理 set/bytes/datetime/PIL.Image/numpy/dataclass 等（:111-169），全败才 raise（:171）。反向 from_json_safe（:173）、入口 dumps/loads（:251/:294，"pickle:" 与无前缀旧格式均按 pickle 论处，:313/:331）。

## 三、外部连接

memory.py import monitoring 的 TokenUsage/Timing/AgentLogger（memory.py:7）与 models 的 ChatMessage（:6）。agents.py 是最大消费者：:52-55 导入三大件，:343 实例化 AgentMemory，:433-434 把 `monitor.update_metrics` 注册为 ActionStep 专属回调（backward compatibility），:350 挂 Monitor。gradio_ui.py:24 导入 ActionStep/FinalAnswerStep。

serialization.py 唯一仓内消费者是 remote_executors.py（:37）：send_variables（remote_executors.py:116）先 dumps（:125），再把 get_deserializer_code() 生成的代码塞进 kernel（:127-130），取回走 from_json_safe（:326）。monitoring.py 除 utils.sanitize_for_rich 外零仓内依赖。

## 四、数据流

单步记账：每轮模型调用+工具执行后构造 ActionStep，append 进 memory.steps；agents.py 触发 step_callbacks.callback，沿 MRO 命中 update_metrics（monitoring.py:100）累加步时与 token 并打印；复盘用 replay(logger)。

serialization 穿越：send_variables 把变量交给 dumps 得 `"safe:{...json}"`；kernel 侧 _deserialize 检查前缀，safe: 走 from_json_safe 还原，pickle: 在 allow_pickle=False 时 raise。

## 五、设计决策

1. **记录与重放分离**：MemoryStep 同供 dict()（落盘）与 to_messages()（喂模型）；summary_mode 分支（如 PlanningStep :175-176 返回空）避免写步时重复注入规划全文——一份数据两个投影。
2. **回调兼容手术**：callback() 按参数个数分新旧回调（:316）——单参只传 step、多参透传 kwargs。
3. **LogLevel 用 IntEnum**：门禁退化为整数比较（:146），字符串经 `LogLevel[level.upper()]` 归一（:144-145）。
4. **log_task 安全注释**（monitoring.py:201-204）：工具日志里的裸 `[/...]` 会让 rich markup 解析器崩溃，内容一律先过 sanitize_for_rich。
5. **SafeSerializer 安全模型**：默认 JSON-only；pickle 显式 opt-in 且双侧弹 FutureWarning（:280-287/:322-345）；无前缀旧格式按 pickle 假定（:331），allow_pickle=False 拒绝。
6. **f-string 代码生成陷阱（本仓最有趣的坑）**：get_safe_serializer_code（:376）为沙箱生成独立版序列化器——inspect.getsource 抓真实现、replace 类名后填进 f-string 模板（:386-394）。模板里因此出现第二份 `SerializationError`（:397）与 `SafeSerializer`（:401）——静态分析误报「重复定义」，真类在 :39/:45，:397/:401 是注入沙箱的字符串字面量。get_deserializer_code（:451）把 allow_pickle 在生成期烤进分支（:475-490）。

## 六、新人提示

- 读序：monitoring.py（最独立）→ memory.py → serialization.py（需配 remote_executors.py）。
- to_messages 喂模型、dict() 落盘，别混用；observations_images 在 dict() 里被 tobytes() 成原始字节（memory.py:84）。
- Monitor 只挂 ActionStep（agents.py:433-434），PlanningStep 不触发——统计口径对不上先查这里；replay(detailed=True) 日志指数膨胀（:254）。
- from_json_safe 对 dataclass 只还原成带 `__dataclass__` 标记的 dict（:238-245），往返后类型降级。
- tests/conftest.py:10 用 pytest_plugins 动态挂 fixtures，autouse 把 verbosity_level 压 OFF——测试无日志是刻意的。
