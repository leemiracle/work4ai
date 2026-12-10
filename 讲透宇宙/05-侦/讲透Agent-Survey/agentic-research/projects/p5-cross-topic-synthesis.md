# P5 两册合并：跨 17 主题对照总表（agent 生态主题抽样 · 甲册＋乙册）

## 0. 定位、证据与用法

- **本卡是什么**：甲册（p5a-substrate-topics-card.md，工具链与底座 9 主题 27 仓 72 页）与乙册（p5b-agent-core-topics-card.md，agent 本体与形态 8 主题 26 仓 75 页）的**主会话合并综合**——53 仓 / 147 页，两册仓集合零重叠。所有底层锚均已过验收扫描（甲册 631 锚/422 唯一 0 越界；乙册 673 锚/441 唯一 0 捏造）；本卡不新增阅读，只做跨册对照，锚全部引自两册已验证清单。
- **两册分工即生态供需两侧**：甲册主题多为「**为 agent 供给**」（引擎/训练/评测/平台/本体环境），乙册主题多为「**是 agent**」（框架/coding/research/computer-use 本体）。合并视角 = 同一批 D1-D14 维度在供需两侧各自的投影。
- **证据模型**（继承两册）：DeepWiki 生成的二手文档；锚＝deepwiki 页文件行号，非源码行号；每主题 2-4 仓、每仓 1-3 页（约占该仓 wiki 5-10%），一切共性是小样本外推；star/抓取快照 2026-10-26~11-19 不齐。
- **用法**：§1 总表供巡览；§2 七条跨册收敛轴与 §3 六条分化谱系是 AGENT-METHODOLOGY 各章的「跨生态实证」素材；§4 D1-D14 供需对照是 #5 写作时的直接取材单；§5 标签噪声教训进 D1 定位章。

## 1. 跨 17 主题对照总表

| # | 主题（册） | 样本仓 | 主供 D 维度 | 一句话共性 | 最值得警惕点 |
|---|---|---|---|---|---|
| 1 | mcp-tools（甲 §2） | hermes-agent、CLI-Anything、hello-agents | D4 | 「注册表＋自描述元数据」是工具层通用骨架；错误回灌与延迟披露控制上下文成本 | 三仓无一为 MCP server 实现（标签与内容脱节）；威胁扫描是 regex 静态匹配，绕过面未讨论 |
| 2 | gpu-systems-llm（甲 §3） | smolagents、onnxruntime、TensorRT-LLM | D13 | 「可插拔后端＋能力协商」在引擎侧与 agent 侧同构 | smolagents 是 agent 框架误入本主题；TRT-LLM 每家 chat 模板一个工具解析器＝「工具调用无统一线格式」税 |
| 3 | training-data（甲 §4） | agent-lightning、open-r1、ART | D9 | GRPO＋「轨迹＋组＋标量奖励」数据契约三方独立趋同；Parquet+ZSTD 是验证过的形态 | 权重一致性机制强度悬殊（网关 drain 300s vs 严格互斥），异步方案选错引入 off-policy 漂移 |
| 4 | awesome-learn（甲 §5） | learn-claude-code、agents-course、generative-ai-for-beginners | D1 | 「模型决策、harness 执行」职责二分是所有教学仓第一课 | 教学深度三级断层（完整 harness→框架使用→单次 API），照单一课程学会误判工程复杂度 |
| 5 | eval-safety（甲 §6） | openai/evals、garak、simple-evals | D11 | 判定与执行分离；LLM judge 须结构化模板＋regex 抽取＋失败默认判错 | simple-evals 已弃维护但数据模型仍被广泛引用；openai/evals 两 agent 评测页自认未覆盖 |
| 6 | infra-platform（甲 §7） | ragflow、OpenHands、FastGPT | D13 | 平台＝可视化编排＋多租户配额＋异步生命周期＋工具归一化四件套 | OpenHands 仓只是前端/控制平面（显式不做执行/沙箱/凭据），按仓画像会高估其执行能力 |
| 7 | multimodal（甲 §8） | owl、lobehub、speech-to-speech | D14 | 多模态有三种架构位置（工具层/模型层/管线层）；异步任务轮询是生成通用形态 | owl 音频工具硬编码 Whisper API 且整体依赖 OPENAI_API_KEY；毫秒级时序只有语音线真正面对 |
| 8 | robotics-sim（甲 §9） | Isaac-GR00T、android_env、open_x_embodiment | D9 | 本体/环境抽象层是第一公民：统一接口＋动作空间显式窄化＋声明式配置驱动 | GR00T 页间 DiT 层数口径不一致（本卡采信 4.1）；VLA 上机器人须引擎级推理优化，研究代码≠可部署 |
| 9 | science-bio（甲 §10） | opencode、healthcare、alphafold3 | D1 | 能力与数据分离＋管线分阶段＋输出自带置信度是跨形态共性 | 甲册标签噪声最大：opencode 是 coding agent、alphafold3 非 agent；healthcare 直接入册第三方 MCP 端点 |
| 10 | agent-framework（乙 §2） | adk-python、agent-framework、openai-agents-python、crewAI | D3、D7 | 「agent 间转移＝一个工具调用」＋确定性引擎给自主性上界＋全生命周期回调拦截 | 编排原语整代废弃（adk 3.5:96），押注单一框架 API 有迁移税 |
| 11 | coding-agent（乙 §3） | cline、aider、SWE-agent、openwork | D8、D3 | 计划-执行显式分层＋审批谓词化＋核心与执行环境解耦 | 安全姿态分化极大：cline 编辑默认放行 vs aider 零审批只靠 git 兜底 |
| 12 | apps-chat（乙 §4） | TradingAgents、marketingskills、executive-ai-assistant | D1、D5 | 领域流程固化为显式角色/节点，不让 LLM 临场发明流程 | 反思回路改 prompt 无回滚机制（executive 4.1），一次坏更新影响全局 |
| 13 | rag-memory（乙 §5） | graphrag、openagent、MiniRAG | D9、D2 | 两阶段索引/查询＋查询模式菜单＋可插拔存储工厂 | 索引 LLM 密集（Fast 降档档存在即自证）；openagent 线性扫描检索 |
| 14 | research-agent（乙 §6） | DeepResearch、AI-Scientist、open_deep_research、asta-theorizer | D6、D11 | 预算/终止硬上限＋中间产物结构化＋LLM-judge 独立评审（各 4/4 成立） | 评审者自身是 LLM，persona 指令可操纵 rubric（AI-Scientist 2.6:308） |
| 15 | prompt-skills（乙 §7） | humanizer、AI-Research-SKILLs、PromptKit | D4、D10 | SKILL.md＝frontmatter＋受控正文＋渐进披露；结构校验进 CI | 分发基础设施≠技能质量：UI 列表硬编码须人工同步 |
| 16 | browser-computer-use（乙 §8） | cua-sample-app、testing-agent-demo、LambdaTest | D8、D11 | 截图-推理-动作循环带回合上限＋证据留存＋实时事件流 | 断言哲学三档并存，视觉 LLM 判定最不可靠；通用生产级样本不在开源抽样内 |
| 17 | research-artifact（乙 §9） | autodiscovery-neurips、action_piece | D10、D7 | 配置驱动＋复现一等＋产物目录化＋显式终止预算 | 出身分类机制不可比（一为 LLM 多 agent、一为纯 ML 训练）；「sandbox」只是本地 shell 字面义 |

## 2. 跨册七条收敛轴（AGENT-METHODOLOGY 的跨生态实证）

以下七条在**两册各自独立抽样**中都反复出现，是比任何单一主题更强的证据。

**轴 1｜注册表＋自描述元数据＝各层通用接口骨架。** 工具层（甲 §2 ToolRegistry/SKILL.md frontmatter）、插件层（甲 §6 Registry YAML/PluginCache）、平台层（甲 §7 工具归一化三件套）、模型层（甲 §8 provider 注册表）、agent 层（乙 §2 agent-as-tool/handoff 即工具）、存储层（乙 §5 Storage 工厂）、技能层（乙 §7 frontmatter）。「名字＋描述＋声明式 schema＋中心路由」在七个层级反复发明，描述质量即该层可用性。

**轴 2｜确定性上界包住自主循环——17 主题中至少 12 主题显式出现。** 甲册：MAX_OPERATIONS/超时（甲 §3）、零方差组丢弃＋组采样（甲 §4）、max_steps（甲 §5）、20 轮上限（甲 §6）；乙册：max_iterations=100 抛异常（乙 §2）、回合上限（乙 §3）、预算熔断＋强制降级回答 4/4（乙 §6）、24 回合上限（乙 §8）、失败预算 6/1＋早停（乙 §9）。共性结论：**自主性从不裸奔，开放式任务一律「预算耗尽→显式降级/退出」而非指望模型收手**。

**轴 3｜上下文是预算资源：渐进披露与压缩是一等设计。** 甲册：延迟披露＋搜索桥接（甲 §2 hermes-agent/5.1:236-240）、技能 100K 上限（甲 §2）、RepoMap token 预算裁剪（乙 §3 aider——同轴跨侧）；乙册：SKILL.md 200-500 行＋references 按需加载（乙 §7）、ReSum 可重启状态（乙 §6 DeepResearch/2.9:230-248）、子课题边界压缩（乙 §6）。工具/技能/记忆/检索四层都在做同一件事：把上下文占用从「全量预载」改成「按需取用＋可回收」。

**轴 4｜错误回灌而非静默吞掉。** 甲册：异常转 Observation＋纠错提示（甲 §2 hello-agents/4.3:298）、错误即字符串的 Critical Rule（甲 §5 learn-claude-code/3.3:161）；乙册：幻觉工具名单独节点承接并回注让模型自纠（乙 §4 executive 2.5:564-579）、并行超额调用返回错误 ToolMessage 让派发者自校正（乙 §6）、改写后自审计步（乙 §7）。错误处理的位置（工具层/编排层/技能层）不同，方向一致：**错误是给模型的观测，不是给日志的废弃物**。

**轴 5｜安全默认值不对称＋fail-closed＋信任分级。** 甲册：技能按来源信任分级＋静态扫描＋变更台账（甲 §2 hermes-agent/8.1:109-110）、干预审计取最严（甲 §8 lobehub）、任务级权限显式授予（甲 §9 android_env）；乙册：编辑放行/执行拦截的不对称默认（乙 §3 cline/10.1:100-115）、外发动作全量人审（乙 §4 executive 1-overview.md:31）、确认回调默认 False 全链失败（乙 §8 cua-sample-app/6.3:83）、凭据服务端直送不落日志（乙 §3 openwork/4.2:192）。两册合计给出安全姿态四象限（IDE 信任人监屏/CLI 信任版本控制/研究信任隔离/平台信任策略层，乙 §3）。

**轴 6｜结构出自代码、判断出自模型：确定性引擎给 LLM 自主性上界。** 甲册：能力协商＋分区器（甲 §3）、语法约束解码从生成侧强制（甲 §3）、DAG/BSP 编排（甲 §7）、声明式任务配置（甲 §9）、管线分阶段（甲 §10）；乙册：确定性引擎＋收敛异常（乙 §2）、领域流程固化不让 LLM 发明流程（乙 §4）、确定性状态机优于 LLM 自选发言人（乙 §9 autodiscovery-neurips/2.2:24）。这是 D1「model is the agent」的反面补充：**模型是决策者，但决策的空间/顺序/边界由代码画定**。

**轴 7｜证据与工件链：产物自带轨迹。** 甲册：评测三件套（report/hitlog/digest，甲 §6）、输出自带置信度＋物理合理性质检（甲 §10 alphafold3/4-core-pipeline.md:100-106）、轨迹 Parquet 落盘（甲 §4）；乙册：回放包五件 ZIP＋SSE 事件流（乙 §8）、中间产物结构化落盘 4/4（乙 §6）、run 级目录化归档（乙 §9）。审计/评测/回放/复现共用同一底座：**每次执行留下可机器消费的证据结构**。

## 3. 分化谱系六轴（选型与断代的真实变量）

1. **自主性谱系**（乙 §6 最完整）：自主工具循环（DeepResearch）→ supervisor 受控派发（open_deep_research）→ 固定阶段管线（AI-Scientist）→ 纯确定性（asta-theorizer）；甲 §10 同构（LLM 在环内 opencode → 环外 healthcare → 无 LLM alphafold3）。同挂「agent」标签自主度差一个数量级。
2. **安全姿态谱系**（乙 §3）：IDE 派信任人监屏 / CLI 派信任版本控制 / 研究派信任隔离 / 平台派信任策略层；甲册补第五种——**引擎派信任语法约束**（TRT-LLM 生成侧强制）。
3. **动作表达力谱系**（甲 §3 ↔ 乙 §8 同构）：代码即动作（smolagents / exec_js REPL，表达力优先付沙箱代价）↔ 结构化调用（TRT-LLM / native 原语，安全优先表达力受限）——同一个取舍在工具调用与 computer-use 两个主题各出现一次。
4. **编排表达力-成本谱系**（乙 §2）：最小原语（openai 两件）→ 中间（crewAI 顺序/层级）→ 通用图/超步引擎（adk/msaf）；表达力与心智负担/迁移税严格正相关，且原语会整代废弃。
5. **断言哲学谱系**（乙 §8）：外置确定性验证 ≈ 代码化断言 > 内置 LLM 视觉判定——「谁来判对错」三档可靠性排序可直接进 D11。
6. **工具粒度谱系**（甲 §2）：函数级（hello-agents）→ 模块级自注册（hermes-agent）→ 进程级 CLI 即工具（CLI-Anything）；粒度越粗，发现机制越靠文档而非 schema。

## 4. D1-D14 两册供需对照（#5 直接取材单）

| 维度 | 甲册供给（条数/主主题） | 乙册供给（条数/主主题） | 合并后最可复用的一条 |
|---|---|---|---|
| D1 定位边界 | 3 / §5 §7 §10 | 3 / §4 §8 | 开篇定义「model is the agent, everything else is harness」（learn-claude-code/1-overview.md:22）＋收尾边界「不是所有 agent 应用都需要 loop，静态技能包+CLI 是合法形态」（乙 §4 marketingskills） |
| D2 模型推理 | 5 / §3 §4 §8 §9 | 4 / §4 §5 §6 | 「模型侧碎片化」统一处置：调用格式解析器族＋能力声明路由＋成本分档（贵模型做低频高价值、便宜模型做高频低价值） |
| D3 Loop-Harness | 5 / §2 §4 §7 §10 | 6 / §2 §3 §6 | 韧性五件套：错误回灌＋截断防模拟＋不收敛显式异常＋预算熔断强制降级＋可重启状态外置 |
| D4 工具层 | 7 / §2 §3 §7 §9 §10 | 5 / §3 §5 §7 §8 | 工具层通用骨架：自描述 schema（给模型）+handler（给运行时）双层契约＋延迟披露＋错误永不抛出只回字符串 |
| D5 记忆 | 4 / §2 §8 §10 | 6 / §2 §4 §5 §6 | 记忆分层（会话/长期知识/技能即过程性记忆/决策教训）＋写入纪律（批内去重、幂等、按维更新约束、延迟结算） |
| D6 规划分解 | 1 / §4 | 4 / §2 §4 §9 | 规划在 agent 本体侧；底座侧唯一强输入＝GRPO 用并行 rollout 组内相对比较替代绝对打分（甲 §4） |
| D7 多 agent | 2 / §8 | 4 / §2 §6 §9 | 转移＝工具调用＋枚举约束防编造；确定性状态机编排优于 LLM 自选发言人 |
| D8 安全 | 5 / §2 §3 §6 §9 §10 | 7 / §2 §3 §4 §7 §8 | 全维度最大供区：默认不对称＋fail-closed＋沙箱分级（AST=开发档、VM/容器=生产档）＋注入防御写进技能正文 |
| D9 数据底座 | 4 / §4 §6 §7 §9 | 4 / §4 §5 | 轨迹标准契约（消息序列+组 ID+标量奖励+logprobs）＋索引/查询模式菜单成对设计＋幂等 upsert＋point-in-time 钳制 |
| D10 开发流程 | 3 / §6 §10 | 5 / §3 §7 §9 | git 作 agent 安全网（清基线-即提交-可撤销）＋「Claude 审 Claude」CI＋确定性 lint＋复现三件套 |
| D11 评测 | 4 / §6 | 6 / §4 §6 §8 §9 | 可复算三件套（独立 RNG+状态隔离+两级结果）＋judge 契约（模板+regex 抽取+失败默认错）＋在线/离线双轨＋输出自带置信度 |
| D12 框架选择 | 3 / §2 §6 | 5 / §2 §3 §7 §9 | 框架三档形态（重型 Registry/正交插件/单文件极简）×选型三变量（扩展×组合×维护）；原语整代废弃税与 SDK 单向依赖层 |
| D13 部署运维 | 5 / §3 §7 §8 §10 | 5 / §2 §3 §5 §6 §8 | 能力声明＋中心分区器（异构扩展通用式）；配置热更新 blue/green＋旧代 drain 不杀会话；昂贵调用前计费 dry run |
| D14 落地形态 | 2 / §7 §8 | 4 / §3 §4 §7 §8 | 低代码编排平台与「控制/执行平面分离」各是一种产品定位；语音打断/犹豫/续说是文本没有的交互维度；文档即程序＝零编译分发 |

条数合计：甲册 53 条、乙册 68 条，D1-D14 十四维两册均无空维。

## 5. 标签噪声与主题边界教训（跨册汇总）

- **跨册至少 7 个明确标签噪声实例**：甲册 §2 三仓无一为 MCP server、§3 smolagents 误入 gpu-systems-llm、§10 opencode（coding agent）与 alphafold3（非 agent）同挂 science-bio；乙册 asta-theorizer（固定管线零自主）、LambdaTest（测试知识包非 computer-use 运行时）、marketingskills（静态技能库无 loop）。**出身/主题分类只能用于排队，不能用于结论**——任何盘点第一步是按仓实际形态重判。
- **「主题内机制不可比」是合法状态**：research-artifact 两仓机制层完全异质（乙 §9），此时主题的结论形态价值大于机制归纳价值，不必强行合并叙事。
- **同主题内密度差真实存在**：毫秒级时序只有语音线面对（甲 §8）、权重一致性只有训练线面对（甲 §4）——跨主题「借经验」前先确认前提条件相同。

## 6. 局限（全部继承自两册，不因合并而减轻）

每主题 2-4 仓、每仓 1-3 页（约 5-10% wiki）；证据为 DeepWiki 二手文档、锚指页文件行号；star 与抓取快照不齐（2026-10-26~11-19）；七条收敛轴是「两册独立样本各自出现」的定性收敛，非统计结论；本卡所有页行锚引自两册已验证清单，未回源码复核；乙册部分未读机制章清单见乙册 §12（adk 7.8 Tool Confirmation 缺读影响 D8 判断等）。

## 回执（主会话 glm-5.4，2026-11-27）

- 产出：本卡为排班件「两册合并成跨 17 主题对照表」，主会话亲做（无工人、无新增阅读）。
- 素材：甲册 §1/§2.3-§12 与乙册 §1/§2.3-§11 全量提取对读（/tmp/p5a-accept、/tmp/p5b-accept 提取件）。
- 自检：§1 表 17 行逐行改写自两册各自跨主题对照表（甲 §11/乙 §10）；§4 条数按两册方法论语输入清单逐维清点（甲 53＋乙 68）；本卡新增页行锚 15 处全部复制自两册已验证锚清单原样（未改数字）；书册引用（甲 §N/乙 §N）不进锚扫。**合并扫描器实测 15/15 OK、0 越界 0 歧义 0 漏**（/tmp/p5-merge-check，甲乙两册 repos/ALIAS 并库，零键冲突）；`executive/1-overview:31` 初版因斜杠阻断正则漏扫，改 `executive 1-overview.md:31` 后入扫。
