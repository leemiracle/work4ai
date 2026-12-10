# 选型证据索引（C 块最省档）

> **一句话**：做 agent 选型或设计审查时，查「哪个对象的哪个设计维度（D1–D14）本机已有带锚结论、去哪读」。只做索引，不新下结论：11 个对象已有按 D 维度写好的对照（给源件行号）；另 20 个框架／agent 只有仓一页，页内条目本来不是按维度组织的，这里把各页「关键机制」的条目按维度归了类，作为入口。
> 数据截止 2026-12-10。维度定义取自 `AGENT-METHODOLOGY.md` §2（L51–64）；行号均为 12-10 现读。包＝`/usr-data/data2/aiplus/agentic-books/`。

## 1 先读什么

| 你要… | 读什么 |
|---|---|
| 维度本身的定义 | `<包>/AGENT-METHODOLOGY.md` §2 L51–64（D1–D14 各自的选择轴） |
| 四个 harness 逐维并排，每格带源码锚 | `<包>/audits/CROSS-COMPARE.md` §1 L32–45；可行性三判断 §2 L47–58；怎么复核 §3 L59 起 |
| 选型流程、场景适配、反模式 | skill `agent-methodology`（`references/design-space.md`、`scenarios.md`、`antipatterns.md`）；它自带的 `evidence-index.md` 是书卡／项目卡／四审计／论文的四层素材账 |
| 一个仓的整体机制（不按维度） | `repo-pages/` 对应页（A 块 47 篇） |

## 2 已有 D 维度对照的 11 个对象（逐维行号）

### 2.1 四个 harness

每格是该审计文末「横向对比速查表」里这一维的行号（每行自带源码锚）；末列是四仓并排表的行号。

| 维度 | codex | deepseek-harness | pi-mono | qda | 四仓并排 |
|---|---|---|---|---|---|
| D1 定位与任务边界 | L368 | L346 | L234 | L367 | L32 |
| D2 模型与推理层 | L369 | L347 | L235 | L368 | L33 |
| D3 Agent Loop 与 Harness | L370 | L348 | L236 | L369 | L34 |
| D4 工具层 | L371 | L349 | L237 | L370 | L35 |
| D5 记忆层 | L372 | L350 | L238 | L371 | L36 |
| D6 规划与任务分解 | L373 | L351 | L239 | L372 | L37 |
| D7 多 agent 协作 | L374 | L352 | L240 | L373 | L38 |
| D8 安全与信任 | L375 | L353 | L241 | L374 | L39 |
| D9 数据与知识底座 | L376 | L354 | L242 | L375 | L40 |
| D10 开发流程 | L377 | L355 | L243 | L376 | L41 |
| D11 评测 | L378 | L356 | L244 | L377 | L42 |
| D12 框架选择 | L379 | L357 | L245 | L378 | L43 |
| D13 部署与运维 | L380 | L358 | L246 | L379 | L44 |
| D14 落地形态 | L381 | L359 | L247 | L380 | L45 |

速查表所在区间：codex L364–384、deepseek-harness L342–360、pi-mono L228–250、qda L363–383。**分维小节只有两份审计是按 D 分节的**（deepseek-harness 的 D1–D14 各一节、起始行 L123 到 L207；pi-mono 起始行 L69 到 L133——查某一维的论证过程读这里）；codex 与 qda 按主题分节（codex §2 L82–212、qda §2 L82–239），速查表行里的小节名即对应主题。

### 2.2 三框架（agentscope／camel／MetaGPT）

`<包>/projects/p3-understand-framework-compare.md` §1「机制对照（D 维逐条）」按维分节：

| 维 | 节 | 行区间 |
|---|---|---|
| D3 | §1.1 | L37–53 |
| D7 | §1.2 | L54–66 |
| D5 | §1.3 | L67–83 |
| D4 | §1.4 | L84–98 |
| D2 | §1.5 | L99–113 |
| D5b | §1.6 | L114–122 |
| D13 | §1.7 | L123–131 |
| D12 | §1.8 | L132–138 |
| D8 | §1.9 | L139–151 |
| D9 | §1.10 | L152–162 |
| D11 | §1.11 | L163–172 |

**未覆盖 D1、D6、D10、D14**。另：§2 横向对照表 L173–190、§3 对 Agent 设计的启示 L191–208、§4 版本差与勘误清单 L209 起。

### 2.3 ZJU-REAL 四仓（HugAgentOS／Polaris／ageval／Easel）

`<包>/projects/p4a-zju-agent-platforms.md` §5「四仓横向对照（D1–D14）」：D1 L198、D2 L199、D3 L200、D4 L201、D5 L202、D6 L203、D7 L204、D8 L205、D9 L206、D10 L207、D11 L208、D12 L209、D13 L210、D14 L211。分仓小节：§1 HugAgentOS L17–68、§2 Polaris L69–124、§3 ageval L125–171、§4 Easel L172–193；§6 对 Agent 设计的启示 L213 起。

## 3 只有仓一页的 20 个对象（条目按维度归类）

下表把 20 个框架／agent 的仓一页里「关键机制」一节的条目，按最贴近的维度归类（人工判读，一条可入多维）。**条目是机制转述、不是按维度下的优缺点判断**——要下选型结论，点进该页、按条目后面带的锚回源件。D1（定位）不列：每页引言块已有一句话定位。

### D2 模型与推理层（9 条）

- [aaif-goose/goose](repo-pages/aaif-goose__goose.md)「Provider trait 三路线」
- [langchain-ai/langchain](repo-pages/langchain-ai__langchain.md)「partners 集成层」
- [huggingface/smolagents](repo-pages/huggingface__smolagents.md)「模型层全覆盖」
- [NousResearch/hermes-agent](repo-pages/NousResearch__hermes-agent.md)「四协议传输自注册环」
- [NousResearch/hermes-agent](repo-pages/NousResearch__hermes-agent.md)「auxiliary_client 辅助路由器」
- [sst/opencode](repo-pages/sst__opencode.md)「Route 四轴组合」
- [anomalyco/opencode](repo-pages/anomalyco__opencode.md)「Route 四轴组合」
- [affaan-m/ECC](repo-pages/affaan-m__ECC.md)「src/llm Python 抽象层」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「模型接入收敛」

### D3 Agent Loop 与 Harness（35 条）

- [openclaw/openclaw](repo-pages/openclaw__openclaw.md)「chat.send 三段责任」
- [openclaw/openclaw](repo-pages/openclaw__openclaw.md)「agent-turn 六阶段管线」
- [aaif-goose/goose](repo-pages/aaif-goose__goose.md)「reply 主循环」
- [aaif-goose/goose](repo-pages/aaif-goose__goose.md)「上下文压缩」
- [openai/swarm](repo-pages/openai__swarm.md)「run() 六步循环」
- [openai/swarm](repo-pages/openai__swarm.md)「流式与非流式共享工具执行」
- [langchain-ai/langchain](repo-pages/langchain-ai__langchain.md)「v1 中间件框架」
- [huggingface/smolagents](repo-pages/huggingface__smolagents.md)「AST 求值执行链」
- [OpenHands/OpenHands](repo-pages/OpenHands__OpenHands.md)「事件宇宙三枚举即词汇表」
- [OpenHands/OpenHands](repo-pages/OpenHands__OpenHands.md)「add_event 是全仓最热写路径」
- [OpenHands/OpenHands](repo-pages/OpenHands__OpenHands.md)「per-callback 单工作线程池」
- [OpenHands/OpenHands](repo-pages/OpenHands__OpenHands.md)「condenser 家族恰 10 实现」
- [SWE-agent/SWE-agent](repo-pages/SWE-agent__SWE-agent.md)「主循环六拍」
- [SWE-agent/SWE-agent](repo-pages/SWE-agent__SWE-agent.md)「requery 自愈不留疤」
- [SWE-agent/SWE-agent](repo-pages/SWE-agent__SWE-agent.md)「token 预检+成本记账双闸」
- [NousResearch/hermes-agent](repo-pages/NousResearch__hermes-agent.md)「auxiliary_client 辅助路由器」
- [NousResearch/hermes-agent](repo-pages/NousResearch__hermes-agent.md)「洋葱模型入站管线」
- [sst/opencode](repo-pages/sst__opencode.md)「会话三态循环」
- [sst/opencode](repo-pages/sst__opencode.md)「overflow 续命链」
- [anomalyco/opencode](repo-pages/anomalyco__opencode.md)「schema 事件内核 29 域」
- [anomalyco/opencode](repo-pages/anomalyco__opencode.md)「V2 会话引擎两层协作」
- [affaan-m/ECC](repo-pages/affaan-m__ECC.md)「可配置 runner+枚举 harness 兜底」
- [affaan-m/ECC](repo-pages/affaan-m__ECC.md)「hooks.json 调度总表」
- [browser-use/browser-use](repo-pages/browser-use__browser-use.md)「Agent 主循环五步」
- [browser-use/browser-use](repo-pages/browser-use__browser-use.md)「三树合一的感知引擎」
- [browser-use/browser-use](repo-pages/browser-use__browser-use.md)「validation_error dict 不 raise」
- [bytedance/deer-flow](repo-pages/bytedance__deer-flow.md)「make_lead_agent 组装线」
- [bytedance/deer-flow](repo-pages/bytedance__deer-flow.md)「dangling_tool_call 的位置精妙」
- [bytedance/deer-flow](repo-pages/bytedance__deer-flow.md)「ThreadState 双自定义 reducer」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「ReAct 循环三文件分工」
- [openJiuwen-ai/jiuwenswarm](repo-pages/openJiuwen-ai__jiuwenswarm.md)「一条消息的旅程（Web chat）」
- [openJiuwen-ai/jiuwenswarm](repo-pages/openJiuwen-ai__jiuwenswarm.md)「Front/Runtime 拆分」
- [ultraworkers/claw-code](repo-pages/ultraworkers__claw-code.md)「runtime agent 循环」
- [ultraworkers/claw-code](repo-pages/ultraworkers__claw-code.md)「turn 双保险」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「进程壳+线程核的并发模型」

### D4 工具层（23 条）

- [openclaw/openclaw](repo-pages/openclaw__openclaw.md)「表驱动方法目录」
- [aaif-goose/goose](repo-pages/aaif-goose__goose.md)「reply 主循环」
- [aaif-goose/goose](repo-pages/aaif-goose__goose.md)「MCP 扩展机制」
- [openai/swarm](repo-pages/openai__swarm.md)「handoff = 工具函数返回 Agent 实例（全仓灵魂，14 行实现）」
- [openai/swarm](repo-pages/openai__swarm.md)「function_to_json 签名即 schema」
- [openai/swarm](repo-pages/openai__swarm.md)「流式与非流式共享工具执行」
- [langchain-ai/langchain](repo-pages/langchain-ai__langchain.md)「v1 中间件框架」
- [huggingface/smolagents](repo-pages/huggingface__smolagents.md)「工具系统多源」
- [SWE-agent/SWE-agent](repo-pages/SWE-agent__SWE-agent.md)「编辑器族三层」
- [SWE-agent/SWE-agent](repo-pages/SWE-agent__SWE-agent.md)「工具束自包含单元」
- [SWE-agent/SWE-agent](repo-pages/SWE-agent__SWE-agent.md)「web_browser 最重扩展」
- [NousResearch/hermes-agent](repo-pages/NousResearch__hermes-agent.md)「terminal_tool 七种执行后端」
- [NousResearch/hermes-agent](repo-pages/NousResearch__hermes-agent.md)「registry 自动发现契约」
- [browser-use/browser-use](repo-pages/browser-use__browser-use.md)「多级回退点击漏斗」
- [browser-use/browser-use](repo-pages/browser-use__browser-use.md)「tools/registry 把任意函数规范化为 kwargs-only 动作」
- [browser-use/browser-use](repo-pages/browser-use__browser-use.md)「MCP 工具一视同仁」
- [bytedance/deer-flow](repo-pages/bytedance__deer-flow.md)「工具三源合一」
- [bytedance/deer-flow](repo-pages/bytedance__deer-flow.md)「Gateway 刻意不做 MCP 初始化」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「Agent 引擎工厂」
- [ultraworkers/claw-code](repo-pages/ultraworkers__claw-code.md)「工具=带权限元数据的数据」
- [NVIDIA/NeMo-Agent-Toolkit](repo-pages/NVIDIA__NeMo-Agent-Toolkit.md)「MCP 是前端家族一员」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「Blocks 注册表」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「AgentMeta 元类自动装配」

### D5 记忆层（12 条）

- [openclaw/openclaw](repo-pages/openclaw__openclaw.md)「agent-turn 六阶段管线」
- [aaif-goose/goose](repo-pages/aaif-goose__goose.md)「会话持久化」
- [openai/swarm](repo-pages/openai__swarm.md)「context_variables 反射注入」
- [huggingface/smolagents](repo-pages/huggingface__smolagents.md)「执行状态跨块保持」
- [OpenHands/OpenHands](repo-pages/OpenHands__OpenHands.md)「condenser 家族恰 10 实现」
- [SWE-agent/SWE-agent](repo-pages/SWE-agent__SWE-agent.md)「registry 空声明是地基」
- [NousResearch/hermes-agent](repo-pages/NousResearch__hermes-agent.md)「两条跨仓血缘级勘误」
- [sst/opencode](repo-pages/sst__opencode.md)「session_entry 两周改名史」
- [anomalyco/opencode](repo-pages/anomalyco__opencode.md)「迁移树可重写」
- [affaan-m/ECC](repo-pages/affaan-m__ECC.md)「ecc2 Rust 控制面巨文件群」
- [bytedance/deer-flow](repo-pages/bytedance__deer-flow.md)「记忆闭环四段」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「模型接入收敛」

### D6 规划与任务分解（3 条）

- [OpenHands/OpenHands](repo-pages/OpenHands__OpenHands.md)「V1 编排心脏是巨石服务」
- [openJiuwen-ai/jiuwenswarm](repo-pages/openJiuwen-ai__jiuwenswarm.md)「skilldev 十阶段全是桩」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「图执行五段链路」

### D7 多 agent 协作（6 条）

- [openai/swarm](repo-pages/openai__swarm.md)「handoff = 工具函数返回 Agent 实例（全仓灵魂，14 行实现）」
- [bytedance/deer-flow](repo-pages/bytedance__deer-flow.md)「make_lead_agent 组装线」
- [bytedance/deer-flow](repo-pages/bytedance__deer-flow.md)「子代理委派防递归」
- [openJiuwen-ai/jiuwenswarm](repo-pages/openJiuwen-ai__jiuwenswarm.md)「Designer 编排」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「队列与总线职责分离」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「子代理资源预算三件套」

### D8 安全与信任（16 条）

- [openclaw/openclaw](repo-pages/openclaw__openclaw.md)「入站准入门控图」
- [openclaw/openclaw](repo-pages/openclaw__openclaw.md)「密钥 revision 快照 IfCurrent 双门」
- [openclaw/openclaw](repo-pages/openclaw__openclaw.md)「fd3 凭据传输」
- [huggingface/smolagents](repo-pages/huggingface__smolagents.md)「安全检查三件套」
- [OpenHands/OpenHands](repo-pages/OpenHands__OpenHands.md)「V1 组合根 11 类注入器」
- [SWE-agent/SWE-agent](repo-pages/SWE-agent__SWE-agent.md)「工具束自包含单元」
- [sst/opencode](repo-pages/sst__opencode.md)「permission 三级裁决」
- [bytedance/deer-flow](repo-pages/bytedance__deer-flow.md)「沙箱虚拟路径+温池」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「RAG 问答生命周期」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「会话级沙箱」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「Agent 引擎工厂」
- [HKUDS/RAG-Anything](repo-pages/HKUDS__RAG-Anything.md)「检索白名单」
- [ultraworkers/claw-code](repo-pages/ultraworkers__claw-code.md)「沙箱与权限执行双柱」
- [ultraworkers/claw-code](repo-pages/ultraworkers__claw-code.md)「工具=带权限元数据的数据」
- [ultraworkers/claw-code](repo-pages/ultraworkers__claw-code.md)「插件契约主动收紧」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「子代理资源预算三件套」

### D9 数据与知识底座（8 条）

- [langchain-ai/langchain](repo-pages/langchain-ai__langchain.md)「partners 集成层」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「RAG 问答生命周期」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「检索底座三件」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「多源接入」
- [HKUDS/RAG-Anything](repo-pages/HKUDS__RAG-Anything.md)「三 Mixin 组合主类」
- [HKUDS/RAG-Anything](repo-pages/HKUDS__RAG-Anything.md)「内容指纹缓存」
- [HKUDS/RAG-Anything](repo-pages/HKUDS__RAG-Anything.md)「页码回放」
- [HKUDS/RAG-Anything](repo-pages/HKUDS__RAG-Anything.md)「模态处理器六继承」

### D10 开发流程（8 条）

- [aaif-goose/goose](repo-pages/aaif-goose__goose.md)「schema 生成链+自测配方（CI 强制）」
- [openai/swarm](repo-pages/openai__swarm.md)「mock_client 假客户端零 API 依赖」
- [langchain-ai/langchain](repo-pages/langchain-ai__langchain.md)「包级独立版本管理」
- [langchain-ai/langchain](repo-pages/langchain-ai__langchain.md)「CI 按差异选测」
- [sst/opencode](repo-pages/sst__opencode.md)「workspace 平铺桶导出」
- [anomalyco/opencode](repo-pages/anomalyco__opencode.md)「beta.ts 自举管线」
- [affaan-m/ECC](repo-pages/affaan-m__ECC.md)「install 安装管线」
- [affaan-m/ECC](repo-pages/affaan-m__ECC.md)「worktree 八态机」

### D11 评测（1 条）

- [ultraworkers/claw-code](repo-pages/ultraworkers__claw-code.md)「行为对等优先」

### D12 框架选择（27 条）

- [openclaw/openclaw](repo-pages/openclaw__openclaw.md)「表驱动方法目录」
- [aaif-goose/goose](repo-pages/aaif-goose__goose.md)「MCP 扩展机制」
- [aaif-goose/goose](repo-pages/aaif-goose__goose.md)「ACP 协议层」
- [langchain-ai/langchain](repo-pages/langchain-ai__langchain.md)「LCEL 声明式组合」
- [langchain-ai/langchain](repo-pages/langchain-ai__langchain.md)「Runnable 接口四类方法」
- [langchain-ai/langchain](repo-pages/langchain-ai__langchain.md)「v1 中间件框架」
- [langchain-ai/langchain](repo-pages/langchain-ai__langchain.md)「partners 集成层」
- [different-ai/openwork](repo-pages/different-ai__openwork.md)「monorepo 包分工」
- [different-ai/openwork](repo-pages/different-ai__openwork.md)「agent 配置原生接入」
- [OpenHands/OpenHands](repo-pages/OpenHands__OpenHands.md)「V1 组合根 11 类注入器」
- [NousResearch/hermes-agent](repo-pages/NousResearch__hermes-agent.md)「四协议传输自注册环」
- [NousResearch/hermes-agent](repo-pages/NousResearch__hermes-agent.md)「洋葱模型入站管线」
- [anomalyco/opencode](repo-pages/anomalyco__opencode.md)「protocol v2 61 端点」
- [anomalyco/opencode](repo-pages/anomalyco__opencode.md)「location-services 位置级服务全集」
- [affaan-m/ECC](repo-pages/affaan-m__ECC.md)「hooks.json 调度总表」
- [affaan-m/ECC](repo-pages/affaan-m__ECC.md)「可配置 runner+枚举 harness 兜底」
- [browser-use/browser-use](repo-pages/browser-use__browser-use.md)「命名约定即注册」
- [HKUDS/RAG-Anything](repo-pages/HKUDS__RAG-Anything.md)「三 Mixin 组合主类」
- [openJiuwen-ai/jiuwenswarm](repo-pages/openJiuwen-ai__jiuwenswarm.md)「ReqMethod 运行时补齐」
- [ultraworkers/claw-code](repo-pages/ultraworkers__claw-code.md)「11 crate workspace 四圈」
- [ultraworkers/claw-code](repo-pages/ultraworkers__claw-code.md)「插件契约主动收紧」
- [NVIDIA/NeMo-Agent-Toolkit](repo-pages/NVIDIA__NeMo-Agent-Toolkit.md)「注册表中心制」
- [NVIDIA/NeMo-Agent-Toolkit](repo-pages/NVIDIA__NeMo-Agent-Toolkit.md)「构建链三段式」
- [NVIDIA/NeMo-Agent-Toolkit](repo-pages/NVIDIA__NeMo-Agent-Toolkit.md)「中间件五族+特例」
- [NVIDIA/NeMo-Agent-Toolkit](repo-pages/NVIDIA__NeMo-Agent-Toolkit.md)「组件跨仓流通」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「Blocks 注册表」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「AgentMeta 元类自动装配」

### D13 部署与运维（13 条）

- [openclaw/openclaw](repo-pages/openclaw__openclaw.md)「generation 代际热重载」
- [different-ai/openwork](repo-pages/different-ai__openwork.md)「Desktop Direct 内嵌 sidecar」
- [different-ai/openwork](repo-pages/different-ai__openwork.md)「故障排查分域成章」
- [SWE-agent/SWE-agent](repo-pages/SWE-agent__SWE-agent.md)「token 预检+成本记账双闸」
- [browser-use/browser-use](repo-pages/browser-use__browser-use.md)「并发加严控」
- [HKUDS/RAG-Anything](repo-pages/HKUDS__RAG-Anything.md)「MinerU 版本门控」
- [HKUDS/RAG-Anything](repo-pages/HKUDS__RAG-Anything.md)「resilience 熔断用 generation 代数检查」
- [HKUDS/RAG-Anything](repo-pages/HKUDS__RAG-Anything.md)「import 时序红线」
- [openJiuwen-ai/jiuwenswarm](repo-pages/openJiuwen-ai__jiuwenswarm.md)「Front/Runtime 拆分」
- [NVIDIA/NeMo-Agent-Toolkit](repo-pages/NVIDIA__NeMo-Agent-Toolkit.md)「构建链三段式」
- [NVIDIA/NeMo-Agent-Toolkit](repo-pages/NVIDIA__NeMo-Agent-Toolkit.md)「中间件五族+特例」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「队列与总线职责分离」
- [Significant-Gravitas/AutoGPT](repo-pages/Significant-Gravitas__AutoGPT.md)「credits FOR UPDATE 计费」

### D14 落地形态（7 条）

- [huggingface/smolagents](repo-pages/huggingface__smolagents.md)「四个用户界面」
- [different-ai/openwork](repo-pages/different-ai__openwork.md)「Desktop Direct 内嵌 sidecar」
- [different-ai/openwork](repo-pages/different-ai__openwork.md)「策略同步链」
- [different-ai/openwork](repo-pages/different-ai__openwork.md)「国际化全量翻译」
- [NousResearch/hermes-agent](repo-pages/NousResearch__hermes-agent.md)「TUI RPC 面」
- [sst/opencode](repo-pages/sst__opencode.md)「TUI」
- [Tencent/WeKnora](repo-pages/Tencent__WeKnora.md)「多源接入」

## 4 口径

- §2 的行号是源件行号（可直接 `sed -n` 读）；§3 的条目标题在页内可用 grep 直接定位。
- §3 归类是人工判读，依据是各页条目的标题与首句，没有回源件复核；一条机制可入多维时重复列出，共 168 条次。
- 20 页里没有对应条目的维度：无——这是仓一页结构决定的（只有「关键机制／已知问题」两节），要补成完整的 20×14 矩阵属 C 块升档。
- 本文件不是主题分册也不是仓一页：不进机检清单，不计入知识单元数。
