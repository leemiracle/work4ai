# libingzheren/Jev-Mem（仓一页）

> ★ 250 · 深度 B · 图谱 307 节点／641 边 · 知识层 27 页 · 克隆 full
> **一句话定位**：System-One-Controlled Agentic Memory（arXiv 2609.23986，2026-09-21 开源，衍生自 MAGMA/MIT 保留）——面向长时运行 agent 的会话记忆系统，核心思想：**高频记忆决策（写入准入/关系判断/检索路由/预算分配）交给轻量 System-One 控制器 Jev，深层推理留给 System-Two LLM**；LoCoMo（GPT-4o-mini）总分 0.777 vs MAGMA 0.700（+11.0%）、构建快 6.6×、查询延迟 -36.7%（onboarding/ONBOARDING.md L7；README.md L9）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **「决策/推理分离」的可运行样本**：Jev（TypeSafe 家族）经 Noul/Choice 原语输出命题概率与分类决策，管七类决策问题（准入/类型/关系/巩固/路由/停止/遍历）；System-Two 只从选出证据合成答案——持久 agent 记忆里「怎么连、去哪搜、够不够」这类高频可类型化决策，专用控制器比每次动用大模型更快更省（onboarding/ONBOARDING.md L7、L33）。
- **消融可比性是设计出来的**：TRG（TemporalResonanceGraphMemory）是与 MAGMA 基线共用的图后端，双构建器同居——成绩差异可归因到控制面（README.md L70）。
- **explain 全量覆盖**：39 篇六节结构覆盖全部 60 个代码文件，1673 个 `文件:行号` 锚全回源校验——本深资产目录比 DeepWiki 快照深一层（README.md L24、L120-L124）。
- **本地化路线**：2026-09 起支持本地 Laya 替换 Jev 做同样决策（onboarding/ONBOARDING.md L7）。
- **诚实边界自述**：论文只报 LoCoMo；LongMemEval 用宽松 scorer 非官方指标、不声称结果；best-of-n 默认 3 有参考偏置（README.md L125-L126）。

## 2 · 关键机制
- **写路径**：cli/JevMemSystem 逐项校验进入→episode_segmenter 借鉴 Nemori 语义边界切 episode→memory_builder 抽取事件、创建 session/episode/event 三层节点；每条观察由 jev_questions 构造准入+多标签类型问题（**合并单次请求**），jev_client 调 Jev 取概率，WritePolicy 译成准入判定与关系生成（onboarding/ONBOARDING.md L27）。
- **读路径**：检索控制器主导——检索槽排队记时长、路由问题评估六维需求、向量+关键词 RRF 融合取锚点、CallBudget 双预算约束批式遍历、真实证据上自适应停止；证据交 System-Two 合成，决策落 DecisionLog 审计（无凭据无内容）（onboarding/ONBOARDING.md L29）。
- **Noul/Choice 协议**：输出「命题概率」而非分级重要性；question ID 不进模型、由指令显式引用状态字段——「三段式命题把 prompt 工程变成测量仪器」（onboarding/ONBOARDING.md L33；README.md L68）。
- **jev_client 工程细节**：SHA256 键 LRU 缓存、SDK retry 归零+外层预算单权威、遵守 Retry-After、CallBudget 双预算、失败封闭（JevUnavailable）；Choice 答案「选中项必为最高概率」自洽校验（onboarding/ONBOARDING.md L33；README.md L67）。
- **准入打分有巧思**：admission 打分 redundancy 用减法非乘法——刻意放过「高价值高冗余」的更新（README.md L69）。
- **改名兼容层**：曾名 Sys1Mem，旧缓存经 cache_compat 兼容（读旧写新，onboarding/ONBOARDING.md L35）；根目录 6 个 sys.modules 转发文件保类身份/pickle/monkeypatch（onboarding/ONBOARDING.md L97；README.md L105）。
- **离线确定性**：pytest 全离线（MockEncoder/fake laya）；CI ubuntu×macos 矩阵 fail-fast 关闭+HF_HUB_OFFLINE=1（onboarding/ONBOARDING.md L85-L86）。

## 3 · 已知问题与边界
- **基准代码两伤**：locomo.py:266 真 bug——score_only_mode 引用未定义 `test_results`，低分题必触发 NameError；best_of_n_selector 装配未用——真执行体是 test_harness 内联重写，:85 调不存在的方法（README.md L76、L89）。
- **query_engine.py:181-188 过拟合**：temporal_keywords 硬编码把 LoCoMo 会话编号焊进引擎（README.md L74）。
- **TRG 休眠缺陷**：trg_memory.py:610-639 的 _infer_latent_edges 拼 prompt 从未发送——时序启发式冒充因果推理（README.md L71）。
- **LongMemEval 金标泄漏**：baseline 用 answer_session_ids 直取会话+prompt 标 "CONTAINS ANSWER"，与 Jev 分支口径倒挂（README.md L82）。
- **口径分裂群**：system.py query `top_k=5` 硬编码 vs config `answer_top_k=15`；关键词增强 trg 传入 'keywords' 键被静默丢弃+CJK 静默 no-op；不可答判定与 llm_judge 双实现（README.md L65、L87、L91）；DeepWiki 页数 README 状态表 26/26 vs REPOS.tsv 27，引言块采后者。
- **macOS 默认 CPU 是刻意的**（Metal abort 无法回退），别「修复」local_device.py（onboarding/ONBOARDING.md L99）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/02-透/讲透Jev-Mem/onboarding/ONBOARDING.md（8 节，15 步 tour） |
| 架构权威 | 仓内 docs/architecture.md（目录职责表权威） |
| 控制面 | 同目录 explain/03-jev-决策客户端-jev-client.md、04-noul-choice-协议-jev-questions.md |
| 写路径与存储 | 同目录 explain/06-记忆构建写路径-memory-builder.md、07-trg-记忆结构-trg-memory.md、08-图存储-graph-db.md |
| 检索与过拟合实证 | 同目录 explain/10-检索引擎-query-engine.md |
| 基准与裁判 | 同目录 explain/12-locomo-基准-benchmarks-locomo.md、13-LongMemEval基准-runner-longmemeval.md、24-LLM裁判-llm-judge.md |
| 全部 60 文件逐件精讲 | 同目录 explain/（39 篇索引在 README.md L61-L108） |
| 行为规格 | 仓内 tests/test_jev_mem.py（58 测试=58 条不变量） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/02-透/讲透Jev-Mem/{README.md、onboarding/ONBOARDING.md}（全读；explain 39 篇经 README 索引转述）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `trg_memory.py:610-639`）系原写手全回源校验（README 载 1673 锚 0 越界），本页照抄未重验。转述声明：未重跑任何基准。
