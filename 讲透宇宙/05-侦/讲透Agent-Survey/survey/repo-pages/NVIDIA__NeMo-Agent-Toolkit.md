# NVIDIA/NeMo-Agent-Toolkit（仓一页）

> ★ 2688 · 深度 B · 图谱 — 节点／— 边 · 知识层 99 页 · 克隆 shallow
> **一句话定位**：NVIDIA 多智能体编排框架（CLI 名 nat，前身 Agent Intelligence Kit/AIQ）——**框架之上的装配层而非又一个 agent 框架**：LangChain/Agno/LlamaIndex/AutoGen/CrewAI/Semantic Kernel/Strands/Google ADK 都是可选后端；用户用一份 YAML 声明「要什么」，NAT 从组件注册表把 LLM/工具/agent/中间件/前端装配成可运行、可服务化、可评测的 workflow（单仓 34 包 uv workspace）（onboarding/ONBOARDING.md L8、L10、L38）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **entry-points 仓外注册架构**：core 不 import 任何外部框架、外部框架包也不进 core——装配靠 importlib entry-points 六组名（nat.plugins/nat.components/nat.front_ends 等），`pip install nvidia-nat-langchain` 后 config.yml 就能写 `_type: react_agent`，无需改 core 一行代码（onboarding/ONBOARDING.md L32-L40）。
- **agent-first 双轨制范本**：AGENTS.md 自我定位 "AI Agent Entry Point"——11 个 skill（SKILL.md+references 深参考）供代理查、docs/source 供人查；**skill-evolution 预编辑门**：改任何 skill 前必须先读 skills/skill-evolution/SKILL.md，用户纠偏/报错/发现 gotcha 后回头评估技能是否该沉淀（onboarding/ONBOARDING.md L73-L75）。
- **17 条甄别勘误（12 条源码级）**：ATIF 全称、MCP 转换器方向、FastAPI 三角色分工等（README.md L55-L77）。
- **评测+数据飞轮双线**：ATIF 轨迹模型+`nat eval`；data_flywheel 从生产 OTEL span 独立线回流微调数据（onboarding/ONBOARDING.md L65）。

## 2 · 关键机制
- **注册表中心制**：`_type` 是万能键——每个组件配置类携带注册名（如 `CalculatorToolConfig(FunctionGroupBaseConfig, name="calculator")`），核心把映射存进 GlobalTypeRegistry（type_registry.py:1423 全进程唯一组件目录）；标准姿势是 register_function/register_function_group 装饰器（onboarding/ONBOARDING.md L24-L28）。
- **构建链三段式**：Builder(ABC)（builder.py:75，全套供给装配方法 add_llm/add_memory_client/add_middleware 等）→WorkflowBuilder.from_config（按 ConfiguredXxx dataclass 暂存组件意图再实例化；detect_llm_frameworks_in_build_fn 构建期探测框架实现一组件多框架）→Workflow（run+result_with_steps）；SessionManager 托管会话池，PerUserBuilderInfo+identity_header 支持多租户隔离（onboarding/ONBOARDING.md L46-L52）。
- **中间件五族+特例**：cache/circuit_breaker/dynamic/logging/timeout 走「实现+config+register」三件套统一挂接；**cache 是全库唯一默认 is_final=True 的中间件**（命中即终结整链）；第六族 hitl 无 register.py——HITLMiddleware 是供继承的抽象层不进 YAML 注册体系，examples 的实际路线是把审批做成普通函数在 agent 循环里调用（onboarding/ONBOARDING.md L54）。
- **MCP 是前端家族一员**：`MCPFrontEndConfig(name="mcp")`，config 里 `general.front_end._type: mcp` 一行即把 workflow 发布成 MCP server（`nat mcp serve`）；反向集成把外部 MCP 工具转成 NAT function（onboarding/ONBOARDING.md L56）。
- **组件跨仓流通**：registry_handlers 提供 publish/pull/search/remove 四协议，pypi/rest 处理器可把组件发布到 PyPI 或远程组件仓，CLI 对应 `nat registry publish/pull`（onboarding/ONBOARDING.md L42）。

## 3 · 已知问题与边界
- **REPOS.tsv 图谱列空**：引言块照写「—」，README 载明图谱实有 8250 节点/17475 边/16 层/16 步 tour（fingerprints 2507 文件@c7e1162a）——用图前先对仓内现状（README.md L9）。
- **ATIF 全称勘误**：是 **Agent Trajectory Interchange Format**（trajectory.py:16 等三处一致），「Agent Tool Interaction Format」为讹传；ATOF=Agentic Trajectory Observability Format（README.md L65）。
- **router_agent 存在但不在 agent/ 目录**：住在 control_flow/——NAT 用目录边界区分「agent=可复用求解函数」vs「control flow=编排节点」（README.md L66）。
- **三处空壳/stub**：cron 前端全文仅 14 行 license 头；core 版 detect_llm_frameworks 是 ImportError 降级 stub（真身在 profiler 包）；core/profiler/{callbacks,forecasting} 是空壳目录（README.md L67、L70-L71）。
- **方向与血脉两勘误**：MCP tool_converter 只服务 server 方向（NAT function→MCP tool），client 方向转换在 client_impl.py:487；loader.py:138 明言保留 aiq entry-points 组向后兼容——仓内大量 aiq_ 类名是前身血脉非新特性（README.md L60、L68）。
- **_type 拼错排查**：报「找不到组件」先确认对应适配器包已安装（entry-points 没注册=组件不存在）；3L 以上数据文件多为 Git LFS 指针本地无真实内容（onboarding/ONBOARDING.md L81）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透NVIDIA/NeMo-Agent-Toolkit/onboarding/ONBOARDING.md（8 节 70 锚，entry-points 与 agent-first 双专节） |
| 注册表与引擎 | 同目录 explain/01-builder-and-workflow-engine.md |
| 中间件体系 | 同目录 explain/02-middleware-chain.md |
| 框架适配器 | 同目录 explain/04-frameworks-langchain.md |
| 评测与 ATIF | 同目录 explain/06-evals-atif.md |
| skills 体系 | 同目录 explain/07-skills-agent-first.md |
| 最小示例解剖 | 仓内 examples/getting_started/simple_calculator/（pyproject+config.yml+register.py 三件套） |
| 勘误总账 | 同目录 README.md §甄别清单（17 条） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；图谱列空照写「—」）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/05-侦/讲透NVIDIA/NeMo-Agent-Toolkit/{README.md、onboarding/ONBOARDING.md}（全读；explain 篇名经 README 索引转述）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `loader.py:128`）系原写手源码 grep 核实（独立复验 0 坏锚），本页照抄未重验。转述声明：未重跑任何基准。
