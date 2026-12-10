# T03 · 上下文工程与压缩（agent 知识分册）

> **一句话定位**：窗口是预算、信息是候选手的策展学——本机有全中文圈罕见的实证线：E1-E8 八实验全跑通（Qwen2.5-0.5B＋智谱 GLM 真跑出曲线），加上四份 harness 审计卡里的压缩机制拆解。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **学科改名有行业共识**：2025 年 Karpathy、Anthropic、Cognition 的工程师不约而同改口「我们做的不是 prompt engineering，是 context engineering」；Anthropic 定义＝为有限窗口从不断膨胀的候选信息宇宙里策展最优 token 集合（`讲透宇宙/01-学/讲透Agent/讲透Context/00-开场白.md L7-16`）。
- **1% 实测是全题题眼**：真实深度研究 agent 的窗口五档组装实测，S4 厨房水槽档 user query 只占 1.0%（1669 tok 里 17 tok）——「prompt engineering 优化那 1%，context engineering 管剩下 99%」（`讲透宇宙/01-学/讲透Agent/讲透Context/00-开场白.md L24-32`）。
- **工具定义是隐藏 token 大户**：3 个工具的 JSON schema（238 tok）比 4 轮对话历史（135 tok）还贵（`讲透宇宙/01-学/讲透Agent/讲透Context/00-开场白.md L36`）；10 工具从全量 schema 改「名字＋一句话」清单 997→219 tok 省 78%，与讲透Skills E2 的 93.1%（38 skill 场景）互证（同文 L37）。
- **满了以后只有三条逃生通道**（Anthropic 长时程三技术）：compaction（窗口内压缩）／note-taking·memory（窗口外持久化）／sub-agent（上下文隔离＋蒸馏），分别对应本单元 Ch05-06／Ch07／Ch08（`讲透宇宙/01-学/讲透Agent/讲透Context/README.md L32-35`）。
- **四操作被本档定为 harness 元语言**：write／select／compress／isolate（本档作者定性，非源书结论），配韧性五件套（`AGENT-METHODOLOGY.md §2 D3 L105`）。
- **压缩有数学下界视角**：2026-08 的 Context Compaction Theory（arXiv 2608.01326）把 compaction 形式化为单向通信复杂度；E6 实验让 Bloom filter 与 LLM 摘要在同等 token 预算下对决，Bloom 97.9%（`讲透宇宙/01-学/讲透Agent/讲透Context/README.md L14、L48`）。
- **记忆接力胜过窗口内压缩**：E7 笔记接力（memory）91.7% ＞ compaction 83.3%（`讲透宇宙/01-学/讲透Agent/讲透Context/README.md L49`）。
- **蒸馏有悬崖**：E8 实测 sub-agent 抽取率 1/2→67%、1/5→17%——隔离省下的上下文以蒸馏损失为代价（`讲透宇宙/01-学/讲透Agent/讲透Context/README.md L50`）。
- **零结果也如实入账**：E2 双模型 24 格全满＝没测出位置效应，这本身被当作重要证据（NIAH 式任务太容易测不出真实退化）（`讲透宇宙/01-学/讲透Agent/讲透Context/README.md L44`；`00-开场白.md L67`）。
- **dsh 的压缩是分级漏斗**：spill→tool-result-pruner→image-offload→compaction-basic 先无损后有损；阈值 min(W×0.8, W−O−65,536)、保留 16%，自述无语料支撑；four characters per token 换算低估 CJK（`audits/deepseek-harness-AUDIT.md L141`）——pi 同病：chars/4 同样低估 CJK（`_kb/digest/audit-pi-mono.md L23`，digest）。
- **Claude Code 的压缩阈值已逆向**：compact 触发阈值为 win−13000（token 差值），8 段式摘要结构＋microcompact（仅当可省 ≥20k token 才动旧 tool_result）（`_kb/digest/card-p1-claudecode-rea-harness.md L25`，digest）。
- **codex 的远程压缩有后门限制**：仅 OpenAI／Azure 端点生效，非 OpenAI 后端接入时该能力降级不可见（`_kb/digest/audit-codex.md L22、L46`，digest）。

## 2 · 关键仓（13 个，数据取自 REPOS.tsv）

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| deepseek-ai/deepseek-harness | 280027 | A | 压缩分级漏斗＋spawn 零父上下文（隔离即丢弃）（`audits/deepseek-harness-AUDIT.md L141、L164`） | audit-deepseek-harness |
| ultraworkers/claw-code | 194966 | A | Session Management and Compaction 独立成章的声明式策略引擎（`SYNTHESIS/REPRESENTATIVE.md L21-25`） | 讲透Understand队列/claw-code |
| anthropics/claude-code | 155483 | A | compact 阈值＋8 段式摘要＋microcompact 的二进制实证来源（`_kb/digest/card-p1-claudecode-rea-harness.md L25`，digest） | card-p1-claudecode-rea-harness |
| openai/codex | 135104 | A | rollout 记忆＋远程压缩端点限制（`_kb/digest/audit-codex.md L22、L25`，digest） | audit-codex |
| earendil-works/pi | — | A | 内核零重试零压缩，重试与溢出恢复全在扩展层（`_kb/digest/audit-pi-mono.md L20`，digest） | audit-pi-mono |
| thedotmack/claude-mem | 116636 | C | Claude Code 记忆压缩插件；仅知识层，未读 | 仅 DeepWiki：讲透Agent/thedotmack_claude-mem |
| mem0ai/mem0 | 68898 | C | 记忆层框架（窗口外持久化通道）；仅知识层，未读 | 讲透mem-bench/mem0ai__mem0 |
| upstash/context7 | 64712 | C | MCP 文档按需注入服务；仅知识层，未读 | 仅 DeepWiki：讲透Agent/upstash_context7 |
| muratcankoylan/Agent-Skills-for-Context-Engineering | 18247 | C | 上下文工程技能包；仅知识层，未读 | 讲透awesome-agent-skills/Agent-Skills-for-Context-Engineering |
| microsoft/LLMLingua | 6783 | C | prompt 压缩研究线；仅知识层，未读 | 讲透Data2补齐/microsoft_LLMLingua |
| bowenliang123/dsh-context | 5031 | C | dsh 上下文实验件；仅知识层，未读 | 讲透Harness/bowenliang123_dsh-context |
| kayba-ai/agentic-context-engine | 2607 | C | 仅知识层，未读 | 讲透AgentEco/kayba-ai_agentic-context-engine |
| NeoLabHQ/context-engineering-kit | 1793 | C | 仅知识层，未读 | 讲透AgentEco/neolabhq_context-engineering-kit |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：窗口到底怎么花掉的 | `讲透Context/00-开场白.md L20-37`（E1 五档表）＋`01-窗口解剖学.md` | 1% 实测＋工具 schema 隐形账单，一页看懂研究对象 |
| 入门：三通道怎么选 | `讲透Context/README.md L38-56`（篇目表） | 13 章目录宪法：满了以后的 compaction／memory／sub-agent 三条路各占一章 |
| 动手：复现压缩实验 | `讲透Context/05-Compaction.md`＋`06-Compaction的数学.md` | E5 三种失败＋幻觉实测；E6 Bloom 97.9% 的可跑对照 |
| 动手：给自己的 harness 加压缩 | `audits/deepseek-harness-AUDIT.md L141` → `讲透宇宙/02-透/讲透DeepSeek-Harness` | 分级漏斗参考实现（先无损后有损的顺序学得走） |
| 选型：sub-agent 隔离值不值 | `讲透Context/08-SubAgent上下文隔离与蒸馏率.md` | E8 蒸馏悬崖量化：1/2→67%、1/5→17% |
| 深挖：Claude Code 压缩真实参数 | `_kb/digest/card-p1-claudecode-rea-harness.md L25` → `讲透ClaudeCode-REA/` | win−13000 阈值＋8 段式＋microcompact，全二进制实证 |
| 深挖：非 OpenAI 后端的压缩降级 | `_kb/digest/audit-codex.md L22、L46-47` | 远程压缩端点限制＋换模型降级链，选型前必读 |
| 方法论定位：四操作 | `AGENT-METHODOLOGY.md §2 D3 L101-116` | write/select/compress/isolate 主表＋qda 反面锚 |
| 看批判与负面结果 | `讲透Context/12-不足与批判收尾.md` | E1-E8 负面结果总账，防只记好消息 |

## 4 · 未决与盲区

- 任务书指定的 `earendil-works/pi` 在 `REPOS.tsv` 查无行（仓表只能收 4 个指定 slug）；pi-mono 审计卡仍在，其 JSONL 树 v3／chars/4 CJK 低估结论可引（`_kb/digest/audit-pi-mono.md L23`，digest）。
- 实验基座外推性：E1-E8 用 Qwen2.5-0.5B（CPU, thread=1）＋智谱 glm-4-flash／glm-5（`讲透Context/README.md L59-63`），结论对大模型的量级未必成立。
- E4 组装消融结论是模型相关的：日期锚救 glm（0→4/4）不救 Qwen（全 0），schema 救 Qwen 字段（0→6/6）（`讲透Context/README.md L46`）——引用时须带模型名。
- codex rollout 记忆与压缩限制均为单 HEAD 快照（shallow 克隆 1 提交，`_kb/digest/audit-codex.md L11、L52`，digest）。
- claude-mem／mem0／context7／LLMLingua 等窗口外通道仓全部仅 C 知识层，无一手机制核对。
- dsh 压缩参数「自述无语料支撑」（no corpus-backed guidance，`audits/deepseek-harness-AUDIT.md L141`）——16% 保留率是工程默认不是实证最优。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（任务书指定 slug 4 仓：codex／deepseek-harness／claude-code／claw-code，＋第 1 列 slug 含 context／LLMLingua／mem0／claude-mem 关键词且 ★≥1700 的 8 仓，共 12 行按第 4 列 ★ 降序）、`STATS.md`、`LAYERS.md`。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。锚根路径：`AGENT-METHODOLOGY.md`、`_kb/digest/`、`audits/` 以 `/usr-data/data2/aiplus/agentic-books/` 为根；`SYNTHESIS/` 以 `/usr-data/data2/repos/agent-repos/` 为根；`讲透Context/…` 以 `/data/usershare/ai/work4ai/讲透宇宙/01-学/讲透Agent/` 为根；其余相对路径以 `/data/usershare/ai/work4ai/` 为根。
- 转述声明：结论转述自上述源件，未重跑任何基准；仓表 ★ 与深度照抄 `REPOS.tsv` 第 4/21 列。
