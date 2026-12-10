---
unit: card-p5a-substrate-topics
title: P5a 工具链与底座类 9 主题（甲册）
type: card
source: projects/p5a-substrate-topics-card.md
level: 工程
topics: [agent 生态抽样, 工具层设计, MCP 集成, 推理引擎, agent RL 训练数据, GRPO, 评测工程, 平台化, 多模态架构, 机器人 VLA, 证据分级, DeepWiki 二手文档]
related: [card-p5b-agent-core-topics, card-p5-cross-topic-synthesis, doc-agent-methodology]
---
# 工具链与底座侧 9 主题 27 仓抽样精读卡（供给视角）
§2-§10 每主题五小节（N.1 主题概况／N.2 逐仓要点／N.3 共性模式／N.4 分化点／N.5 对方法论的输入），尾部带跨主题对照表与 53 条 D 维输入清单。给设计工具层/评测/训练数据/平台子系统的 agent 当机制字典。

## 根本价值
解决「供给侧 27 仓逐个读太贵」：每仓只读 1-3 页 DeepWiki 精页，压成逐仓机制要点＋按成立仓数计数的共性模式，证据纪律严格——三级证据强度（明文＞未提及＞常识禁用）、共性不足三仓降级、锚全为 deepwiki 页文件行号非源码行号（L5）；631 处锚过验收扫描 0 越界 0 捏造（L529）。

## 关键结论
- §2 mcp-tools：hermes-agent 重型/MCP/插件工具默认延迟披露，用 tool_search/tool_describe/tool_call 桥接工具替换模型可见 schema（L48）；技能按四级来源信任分级＋SHA256 内容寻址台账可单步回滚（L48）。
- §3 gpu-systems-llm：TRT-LLM 的 MODEL_TYPE_TO_TOOL_PARSER 注册表覆盖 14+ 键——每家 chat 模板一个解析器＝「工具调用无统一线格式」税（L87）；smolagents 五层 AST 沙箱被页内自定性 development-only，生产须 VM/容器隔离（L83）。
- §4 training-data：GRPO＋「轨迹＋组＋标量奖励＋logprobs」数据契约三仓独立趋同（L124）；Parquet+ZSTD 比 JSONL 省约 25 倍空间（L121）；权重一致性机制悬殊（网关 drain 300s vs ART 严格互斥），异步方案选错引入 off-policy 漂移（L399）。
- §5 awesome-learn：教学深度三级断层（完整 harness→框架使用→单次 API），照单一课程学会误判工程复杂度（L167、L400）；"the model is the agent" 被钉为 D1 开篇定义（L153、L173）。
- §6 eval-safety：可复算三件套＝每样本独立 RNG＋逐样本状态隔离（L188）＋两级结果结构（L192）；LLM judge 契约＝结构化模板＋regex 抽取＋失败默认判错（L192）。
- §7 infra-platform：平台四件套＝可视化编排＋多租户配额＋异步生命周期＋工具归一化（名称/schema/鉴权）（L402）；OpenHands 仓显式声明不负责执行/沙箱/凭据（L227）。
- §8 multimodal：多模态有三种架构位置——工具层（owl 工具箱）／模型层（lobehub provider 路由）／管线层（speech-to-speech 即系统本体）（L283）；owl 音频工具硬编码 Whisper API 且整体依赖 OPENAI_API_KEY（L267）。
- §9 robotics-sim：本体/环境抽象第一公民＝统一接口（L323）＋动作空间显式窄化（L324）＋声明式配置驱动（L325）；VLA 上机器人必须引擎级优化（eager→TRT 约 3 倍）（L313、L341）；跨本体两代路线＝OXE 统一数据格式＋单一模型 vs GR00T per-embodiment 投影器（上限 32 本体）（L331）。
- §10 science-bio：九主题中标签噪声最大——opencode 是终端 coding agent、alphafold3 根本非 agent（L352、L377）；healthcare 直接入册第三方 MCP 端点、信任边界未讨论（L380）；「Claude 审 Claude」CI 是 LLM 参与代码评审的产品化实例（L362）。
- §12 输入清单按 D1-D14 逐维给 53 条一句话＋来源锚，是本卡对方法论最直接的产出（L407-465）。

## 去哪查
- L1-5 §0 头部：口径与证据强度
- L7-38 §1 抽样与阅读覆盖表：27 仓逐仓读页/全文或部分/页行数
- L40-74 §2 mcp-tools（五小节）：hermes-agent／CLI-Anything／hello-agents
- L75-108 §3 gpu-systems-llm（同）：smolagents／onnxruntime／TensorRT-LLM
- L109-144 §4 training-data（同）：agent-lightning／open-r1／ART
- L145-179 §5 awesome-learn（同）：learn-claude-code／agents-course／generative-ai-for-beginners
- L180-214 §6 eval-safety（同）：openai/evals／garak／simple-evals
- L215-256 §7 infra-platform（同）：ragflow／OpenHands／FastGPT
- L257-299 §8 multimodal（同）：owl／lobehub／speech-to-speech
- L300-345 §9 robotics-sim（同）：Isaac-GR00T／android_env／open_x_embodiment
- L346-392 §10 science-bio（同）：opencode／healthcare／alphafold3
- L393-406 §11 甲册跨主题对照表：9 行「主题｜共性｜最值得警惕点」
- L407-465 §12 给 AGENT-METHODOLOGY 的输入清单：D1-D14 共 53 条带来源锚
- L466-483 §13 未核实与局限：8 条
- L484-524 回执：覆盖/字数/最有价值 3 发现/最站不住 2 处
- L525-536 验收记录：锚扫/引语/覆盖对账/纪律/就地更正

## 何时来查
- 问「工具层/MCP 集成怎么做」→ L40-74＋L215-256
- 问「agent RL 训练数据契约/评测可复算」→ L109-144＋L180-214
- 问「某 D 维度有哪些供给侧证据」→ L407-465 逐条取，再按锚回主题节
- 问「某仓机制画像」→ 按上表定位主题节读逐仓要点

## 局限与勘误
- §13 自陈 8 条（L466-483）：结论基于 DeepWiki 二级叙述未核源码；§9/§10 减读（android_env 3.3、OXE 3.1、alphafold3 4.1-4.5 未读）；GR00T 页间 DiT 层数口径冲突本卡采信 4.1；主题标签与仓本体脱节 6 例；性能数字为快照时点。
- 回执自报最站不住 2 处（L517-519）：§6「三档框架形态」仅 3 仓支撑且 simple-evals 已弃维护；减读致 OXE/alphafold3 证据链偏短。
- 验收记录（L525-536）：631 锚/422 唯一全过、引语 20 条全核、篇幅超任务书带约 1.7 倍按现状收（L529、L532）；就地更正 1 处引语大小写（L534）。
