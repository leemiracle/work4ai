# openJiuwen-ai/jiuwenswarm（仓一页）

> ★ 8564 · 深度 B · 图谱 — 节点／— 边 · 知识层 43 页 · 克隆 full
> **一句话定位**：openJiuwen-ai 旗舰开源多智能体 swarm 框架（Apache-2.0，v0.2.5.beta1，发布名 workswarm≠仓名）——「懂你所想自主演进，蜂群协作完成复杂任务」的**完整 Agent 操作系统而非编排库**（渠道/执行内核/Skill 自演进/Designer 编排/CUA 全栈）；双顶层包同根部署+jiuwenbox 沙箱侧车（onboarding/ONBOARDING.md L7、L9-L10）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **Agent OS 形态的全栈样本**：16 层依赖从基础设施→核心引擎→子系统→渠道/前端全覆盖；约 400 个 skill/plugins 资产+CUA SDK 142 backends+359 组件 Web 前端（onboarding/ONBOARDING.md L17-L24）。
- **一条命令双进程**：app.py 钉版 Orchestrate AgentServer+Gateway in two processes (split layout, one command)；14 个 console scripts 覆盖桌面一键/pip/源码 uv 三通道（onboarding/ONBOARDING.md L52、L55）。
- **Skill 资产丰富**：内置 35 个 skill（全仓 53 个 SKILL.md）被 server runtime 反向加载；五路远程安装（skillnet/teamskillshub/clawhub/git clone/管理面预置）（onboarding/ONBOARDING.md L12、L61）。

## 2 · 关键机制
- **一条消息的旅程（Web chat）**：webClient 单例（5 次重连/15s 超时）→gateway channel_manager+mode_matrix 把前端三值 mode 组合成 canonical 模式串（work_mode×mode 正交）→WebSocket 连 AgentServer 发 E2AEnvelope JSON→agent_ws_server.py:1222（14735 行/264 方法全仓枢纽）_handle_message 按 ReqMethod 分发（已搬出的走 dispatch.py:127 HANDLERS 查表）→AgentManager 按 (channel_id,mode) 从 agent_warm_pool 预热池借出→DeepAdapter 执行（interface_deep.py:1799，22839 行/535 方法，封装模型凭据/KV cache/rails/权限/沙箱/team）→回包（任务队列先进后出新任务优先，chatStore.ts 2408 行按 conversationKey 隔离渲染）（onboarding/ONBOARDING.md L32-L38）。
- **Front/Runtime 拆分**：runtime_supervisor.py:3 钉版「This process does not execute Agent turns」（只监督 Worker）；worker 写落在 IPC、永不落 Front 端口；lifecycle.py:12 ReadinessState 八态状态机（STARTING→TRANSPORT_READY→…→AGENT_READY+DEGRADED/DRAINING/FAILED）（onboarding/ONBOARDING.md L53-L54）。
- **ReqMethod 运行时补齐**：message.py:27 用 object.__new__ 直写 Enum 私有注册表，pin 35+ 未发布线协议方法（TRAJECTORY_*/SKILLDEV_*/MCP_APP_*），上游发布同名自动让位——依赖 CPython 实现细节，值冲突即 RuntimeError，升级协议包首查此处（onboarding/ONBOARDING.md L67）。
- **Designer 编排**：orchestration.py 4539 行 Director+node_agent.py 逐节点装 DeepAgent，契约真源 common/schema/designer_graph.py 三方共享；A2UI protocol.py v0.8 让 agent 输出直接变 UI（onboarding/ONBOARDING.md L44）。
- **skilldev 十阶段全是桩**：init→plan→…→package 骨架已建但 grader 被注释、评分恒 pass_rate=0.0、generate 产出占位文件（onboarding/ONBOARDING.md L63）。

## 3 · 已知问题与边界
- **REPOS.tsv 图谱列空**：引言块照写「—」，ONBOARDING 头载明图谱实有 19290 节点/39329 边/16 层/16 步 tour@8827ad7b——用图前先对仓内 .understand-anything/ 现状（onboarding/ONBOARDING.md L3）。
- **三大 god-class≈5 万行**：AgentWebSocketServer 264 方法/14735 行、JiuWenSwarmDeepAdapter 535 方法/22839 行、SkillManager 317 方法/12475 行——改 agent 行为必经，grep 方法名比理解边界快；改 god-class 用 grep 定位小步提交别重构（onboarding/ONBOARDING.md L71、L90）。
- **两处不可用断链**：skilldev 十阶段全是桩（grader 被注释、评分恒 0.0、generate 产占位文件）——「Skill 自演进」端到端跑通前别指望；delayed-restart-app 双重断链（import jiuwenswarm.paths 模块不存在，真源 common/utils.py:1766；启动目标 scripts/ 只有 3 个 js）一执行就崩（onboarding/ONBOARDING.md L63、L72-L73）。
- **TEAMATE_MODE typo 三处一致**：config_service.py:104 等三处均少个 M——一致所以能跑，按正确拼写读的拿空值；gateway/common/config.py 是母仓裁剪副本，改配置逻辑须双边同步（onboarding/ONBOARDING.md L75-L76）。
- **付费端点硬编码旁路**：advanced-daily-report 的 ai_analyzer.py:107 硬编码 glm-4.7+api/paas/v4，绕过 config.yaml 模型资源体系；opencode_zen.py:64-74 把 UA 伪装成 opencode 绕免费层限流（onboarding/ONBOARDING.md L77-L78）。
- **README 链接腐烂**：42 条仓内链接 40 条指向已裁剪的 docs/ 树——找文档看 .doc_project_maintainer/INDEX.md（onboarding/ONBOARDING.md L80）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透openJiuwen-ai/jiuwenswarm/onboarding/ONBOARDING.md（8 节，16 层+16 步 tour 压成 3 天计划+避坑三原则） |
| 消息全链路 | 同 ONBOARDING §3（七步旅程，权威叙述 .doc_project_maintainer/project/flows/gateway-agentserver-e2a-chat.md） |
| skill 机制 | 仓内 server/runtime/skill/skill_manager.py（巨型门面，grep 定位） |
| 扩展样板 | 仓内 extensions/video_duplex/（插件挂双端样本） |
| 线协议 | 仓内 sdks/PROTOCOL.md+common/schema/message.py |
| 文档真源 | 仓内 .doc_project_maintainer/INDEX.md（455 文件审计签名体系） |
| 章节全貌 | 同目录 deepwiki/INDEX.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；图谱列空照写「—」）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/05-侦/讲透openJiuwen-ai/jiuwenswarm/onboarding/ONBOARDING.md（全读；该深资产目录无 README.md，deepwiki/INDEX 未展开）。共 1 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `agent_ws_server.py:1222`）系原写手源码逐锚核实，本页照抄未重验。转述声明：未重跑任何基准。
