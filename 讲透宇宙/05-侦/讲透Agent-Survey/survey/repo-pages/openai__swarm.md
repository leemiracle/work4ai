# openai/swarm（仓一页）

> ★ 22130 · 深度 B · 图谱 194 节点／357 边 · 知识层 23 页 · 克隆 symlink
> **一句话定位**：OpenAI 官方教育向（experimental, educational）极简多 agent 编排框架——约 292 行 agent 对话循环加「工具函数返回 Agent 实例即完成 handoff」一个原语，把 multi-agent orchestration 讲到理论最简；README.md:5-6 已挂 IMPORTANT 横幅声明被 OpenAI Agents SDK 取代。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **产线框架的裸机教材**：Agents SDK 的 `handoff()`、`context_variables` 注入、函数签名→tool schema 转换，在 Swarm 里各只有一个最简实现（分别落在 `swarm/core.py:76`、`swarm/core.py:120`、`swarm/util.py:31`）（onboarding/ONBOARDING.md L11）
- **核心与示例 1:10 体量倒挂的教育仓形态签名**：框架本体六文件约 513 行，`examples/` 九族 50+ 个 Python 文件；图谱 8 层里 L01 框架核心、L02-L06 全是示例族（onboarding/ONBOARDING.md L12）
- **无状态设计哲学**：自称 "A lightweight, stateless multi-agent orchestration framework"——`run()` 每次 deepcopy 入参从零驱动，状态由调用方持有（onboarding/ONBOARDING.md L14）
- **2024-10 归档态的考古价值**：教学遗产价值大于使用价值，适合作为 handoff 概念的第一课（onboarding/ONBOARDING.md L9）

## 2 · 关键机制
- **handoff = 工具函数返回 Agent 实例（全仓灵魂，14 行实现）**：`handle_function_result`（`swarm/core.py:71-87`）用 match/case 三态归一——`Result()` 显式三合一（文本+agent+上下文变量）、`Agent()` 裸 handoff 包装成过渡话术、普通返回值 `str(result)` 包成 Result；没有路由表没有消息总线（onboarding/ONBOARDING.md L54-60）
- **context_variables 反射注入**：只有函数签名真的声明了该形参（检查 `func.__code__.co_varnames`）才注入（core.py:120-121），schema 化时从模型视野里摘掉——模型永远看不见这个参数（onboarding/ONBOARDING.md L42、L62-64）
- **function_to_json 签名即 schema**：`inspect.signature`+类型映射表，docstring 整段成为工具 description；未标注类型的形参一律按 `"string"` 处理——模型拿到的类型提示可能失真；不支持嵌套 pydantic 模型，Agents SDK 后来补全的正是这块（onboarding/ONBOARDING.md L66-68）
- **run() 六步循环**：动态 instructions 每轮重新求值前置→工具 schema 化隐藏 ctx→取 completion（打 `message.sender` 转 dict 摆脱 SDK 类型）→终止判定（无 tool_calls 或 `execute_tools=False`）→执行工具（幻觉工具不抛异常只回错误 tool 消息）→状态回写与 handoff 判定（onboarding/ONBOARDING.md L39-46）
- **流式与非流式共享工具执行**：`run_and_stream`（core.py:139-229）以 yield 驱动、哨兵包裹、现场 merge_chunk 聚合后手工重建 ToolCall 对象——复用同一个 `handle_tool_calls`（onboarding/ONBOARDING.md L70-72）
- **mock_client 假客户端零 API 依赖**：mock 的是网络层而非数据层，用真实 openai SDK 类型拼装应答体，core.py 的真实路径全程被走到（onboarding/ONBOARDING.md L91）

## 3 · 已知问题与边界
- **判分器缺括号恒 False bug**：`eval_function.py:61` 写 `n.lower == ground_truth.lower():`——bound method 引用永不等字符串，name 判分器实际恒返回 False（onboarding/ONBOARDING.md L109）
- **personal_shopper 断链 import**：`main.py:6` 引 `swarm.agents` 模块仓内不存在，运行必 ImportError；同文件给 Agent 传 `description=` 参数但模型无该字段，两段职责描述被 pydantic 静默丢弃从未进入模型（onboarding/ONBOARDING.md L110）
- **双 Swarm 撞名不同物**：`swarm/core.py:26` 是对话循环，`src/swarm/swarm.py:11` 是任务调度门面，零继承零复用（onboarding/ONBOARDING.md L111）
- **support_bot Qdrant 端口三重错位**：compose 映射 6335:6335 但镜像监听 6333、客户端连默认 6333——照 README 走必连接失败（onboarding/ONBOARDING.md L113）
- **setup.cfg 死依赖**：numpy/requests/tqdm 全仓零引用；run_and_stream 流式 sender bug——用初始 agent 而非 active_agent 标注（onboarding/ONBOARDING.md L112；README.md L26）
- **幽灵目录**：`examples/customer_service/` 与 `_lite` 无源码仅剩 session 日志（onboarding/ONBOARDING.md L116）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（六步循环+示例族地图） | onboarding/ONBOARDING.md |
| handoff 机制精读 | explain/02-handoff-机制.md |
| 签名→schema 转换规则 | explain/03-types-与工具转换.md |
| airline 三层五 Agent 全流程 | explain/04-airline-全流程示例.md |
| RAG 工具化示例 | explain/05-support-bot-rag示例.md |
| 流式引擎沙盒与测试床 | explain/06-streaming-引擎沙盒与测试.md |
| 勘误清单 15 条精选 | README.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`README.md`；`onboarding/ONBOARDING.md`；图谱元信息 `/usr-data/data2/repos/agent-repos/openai/swarm/.understand-anything/meta.json`（82 文件@6af0b4ca）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
