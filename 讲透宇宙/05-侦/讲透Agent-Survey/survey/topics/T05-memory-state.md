# T05 · 记忆与状态（agent 知识分册）

> **一句话定位**：窗口之外的持久化——「全塞会爆，不塞会失忆」的分层／遗忘工程；本机有策展单元（讲透记忆五幕）＋mem-bench 8+1 仓 DeepWiki 基座＋四 harness 审计的记忆形态对照；`REPOS.tsv` 现筛 L6记忆状态 11 仓（全部 C 知识层）加 Jev-Mem。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **核心冲突三重障碍**：context window 有限（200 万 token 也会被长对话填满）／检索精度有限（全塞进去≠能找到）／成本与延迟——「全塞会爆，不塞会失忆」是整条线的发动机（`讲透宇宙/01-学/讲透Agent/讲透记忆/README.md L30-36`）。
- **总洞察：记忆不是存储，是遗忘工程**——不遗忘的 Agent 被噪声淹没，会精准遗忘的才像活物；Ebbinghaus 1885 遗忘曲线是全部数学的底座（`讲透记忆/README.md L69`）。
- **Anthropic 官方降温主张**：先优化 context 再谈记忆（prompt caching 90% off），「记忆是 context 工程的子集」（`讲透记忆/README.md L56`）；本机 E7 实验同向：笔记接力（memory）91.7% ＞ compaction 83.3%（`讲透宇宙/01-学/讲透Agent/讲透Context/README.md L49`）。
- **D5 主表：记忆分层＋写入纪律**——会话内状态／长期知识／技能即过程性记忆／决策教训四层；写入纪律＝批内去重、幂等、按维更新、延迟结算；存储按读写模式选：语义回忆＝向量库、显式事实＝KV／关系表（`AGENT-METHODOLOGY.md §2 D5 L138`）。
- **记忆卫生三件套有定量参数**：TTL 分层／近重复 >0.95 合并／每周 ×0.95 软衰减——过时或矛盾的记忆会污染 agent 行为，幻觉入库会形成反馈循环（`AGENT-METHODOLOGY.md §2 D5 L138`）。
- **模型子 agent 合并记忆默认不选**：一次坏合并持久影响此后所有会话（codex cr/memories/README.md:111-115 反面锚；该仓配有断网／仅本地写护栏）（`AGENT-METHODOLOGY.md §2 D5 L145`）。
- **四 harness 的记忆形态四种答案**：dsh 会话内记忆即日志、跨会话靠外挂 MCP；codex rollout 全量落盘可 resume/fork、检索为子串匹配；pi-mono JSONL 会话树 v3、无跨会话长期记忆；qda 无 harness 级记忆、agent 的 `notes/` 是唯一跨回合记忆（`_kb/digest/audit-cross-compare.md L23`，digest）。
- **2024-2026 军备竞赛格局**：mem0 Oryza（LLM 抽取事实→向量+图谱双存储→检索融合，比 LangChain Memory 快 11×）；Letta/MemGPT（OS 分级内存＋LLM 自主管理 page in/out）；Augment Context Engine（60 万 token 真实可用，coding 杀手锏）（`讲透记忆/README.md L48-57`）。
- **Memory-as-File 是实测最大架构趋势**：Markdown 真相源＋索引投影、用户可直接手改，44 仓实测 6/29 高星仓收敛此形态（`讲透记忆/README.md L58`）。
- **mem-bench 8+1 仓 DeepWiki 基座全绿**：mem0 81 页／MemOS 79 页／cognee 103 页／MIRIX 47 页／graphiti 55 页等全 TRUE_100，合计 445 页 ≈11.5MB（`讲透mem-bench/README.md L5-16`）。
- **letta 门面仓勘误（引用前必读）**：DeepWiki 索引的是门面前旧快照，源码分析以 archive 分支为准（`讲透mem-bench/README.md L14`）；其 10 页薄索引与 Repository Structure and Migration 成章＝MemGPT→letta 改名史印记，记忆最小骨架样本（`SYNTHESIS/REPRESENTATIVE.md L71`）。

## 2 · 关键仓（12 个，数据取自 REPOS.tsv）

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| thedotmack/claude-mem | 116636 | C | Claude Code 记忆压缩插件；仅知识层，未读 | 仅 DeepWiki：讲透Agent/thedotmack_claude-mem |
| mem0ai/mem0 | 68898 | C | 工程化最成熟的开源记忆层（向量+图谱双存储，快 11×）（`讲透记忆/README.md L52`） | 讲透mem-bench/mem0ai__mem0 |
| MemPalace/mempalace | 60540 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/MemPalace_mempalace |
| TencentCloud/TencentDB-Agent-Memory | 30835 | C | 腾讯 agent 记忆数据库（TencentDB L0-L3+Skill 分层线）；仅知识层，未读 | 仅 DeepWiki：讲透Agent/TencentCloud_TencentDB-Agent-Memory |
| rohitg00/agentmemory | 30329 | C | 仅知识层，未读 | 讲透ai-trending/agentmemory |
| gastownhall/beads | 28699 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/gastownhall_beads |
| letta-ai/letta | 25428 | C | MemGPT 后继：OS 式分级内存＋LLM 自主 page in/out（`讲透记忆/README.md L53`） | 讲透mem-bench/letta-ai__letta |
| MemoriLabs/Memori | 17562 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/MemoriLabs_Memori |
| NevaMind-AI/memU | 14620 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/NevaMind-AI_memU |
| EverMind-AI/EverOS | 13895 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/EverMind-AI_EverOS |
| MemTensor/MemOS | 12377 | C | MemCube 生命周期记忆操作系统线；仅知识层，未读 | 讲透mem-bench/MemTensor__MemOS |
| libingzheren/Jev-Mem | 250 | B | 02-透 全链单元（图谱）；本分册未读 | 02-透/讲透Jev-Mem |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：记忆的原语与权衡 | `讲透记忆/README.md L38-46`（五幕总览） | 直觉→数学→代码（numpy 200 行 Memory 类）→失败模式→选型决策树的完整路径 |
| 入门：先记忆还是先优化 context | `讲透记忆/README.md L56`＋`讲透Context/07-记忆.md` | Anthropic 官方主张＋E7 实验双向验证 |
| 选型：存储怎么选 | `AGENT-METHODOLOGY.md §2 D5 L134-148` | 主表＋三备选适用条件（语义回忆 vs 显式事实） |
| 选型：应用场景决策树 | `讲透记忆/05-应用-记忆架构选型.md` | 客服／coding／陪伴／RAG 增强四场景 |
| 动手：抄记忆卫生参数 | 同 D5 `L138` | TTL 分层／>0.95 近重复合并／每周 ×0.95 软衰减 |
| 深挖：某仓 DeepWiki 深读 | `讲透mem-bench/README.md L5-14` | 8+1 仓页数与 commit 锚，按需进仓 |
| 深挖：四 harness 记忆形态 | `_kb/digest/audit-cross-compare.md L23` → `audits/CROSS-COMPARE.md` | 四家四种位置的一页对照 |
| 看趋势：Memory-as-File | `讲透记忆/README.md L58` → `Agent记忆系统案例/topics-memory-3Kplus/00-总览与横向综合.md` | 44 仓实测最大架构趋势 |
| 看失败模式 | `讲透记忆/04-不足-记忆的失败模式.md` | 污染／幻觉固化／隐私／冷启动／「记忆的诅咒」 |

## 4 · 未决与盲区

- **全层无一深研**：L6记忆状态 11 仓全部 C 知识层（`STATS.md L37`），mem0／letta／MemOS 等头部仓无本机图谱与审计卡——机制结论只能引 DeepWiki 与源件转述。
- 讲透记忆单元 status=in_progress（2026-08-13 更新，`讲透记忆/README.md L13、L22`），五幕是否全部落盘未核验，逐章引用前先 `ls`。
- mem-bench 是 DeepWiki 基座（内容质量以 DeepWiki 生成质量为上限）；「源码深挖产物在 memory-line/」非本分册白名单，未引（`讲透mem-bench/README.md L16`）。
- letta 门面仓陷阱（见 §1 末条）：引用 letta 结论必须区分 DeepWiki 快照与 archive 分支两个口径（`讲透mem-bench/README.md L14`）。
- mem0「快 11×」等关键数字为厂商自报（讲透记忆 README 转述 2025 Oryza），无本机复现（`讲透记忆/README.md L52`）。
- Memory-as-File 的 6/29、44 仓口径出自 `Agent记忆系统案例/topics-memory-3Kplus/00-总览与横向综合.md`（转述件），回该件核对后再外引（`讲透记忆/README.md L58`）。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（第 6 列 layer12=L6记忆状态 11 仓，＋任务书指定 libingzheren/Jev-Mem（250★／B）；letta-ai/letta 已在 L6 层内；共 12 行按第 4 列 ★ 降序）、`STATS.md L37`、`LAYERS.md L132-144`。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。锚根路径：`AGENT-METHODOLOGY.md`、`_kb/digest/` 以 `/usr-data/data2/aiplus/agentic-books/` 为根；`SYNTHESIS/` 以 `/usr-data/data2/repos/agent-repos/` 为根；`STATS.md`／`LAYERS.md` 以 `/usr-data/data2/aiplus/agent-survey/` 为根；`讲透记忆/`、`讲透Context/` 以 `/data/usershare/ai/work4ai/讲透宇宙/01-学/讲透Agent/` 为根；其余相对路径以 `/data/usershare/ai/work4ai/` 为根。
- 转述声明：结论转述自上述源件，未重跑任何基准；仓表 ★ 与深度照抄 `REPOS.tsv` 第 4/21 列。
