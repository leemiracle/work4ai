# T12 · 评测、可观测与安全（agent 知识分册）

> **一句话定位**：怎么验（断言阶梯）、怎么看（观测平台）、怎么锁（权限沙箱）。本机两条清单：十二层 L7评测观测 11 仓（A 0／B 1／C 10）＋harness 线 L4评测Harness 10 仓（C 8／D 2）；方法论资产最厚——D8/D11 两维、四仓审计横向对比、五级验证阶梯教程章、Claude Code 权限沙箱逆向册。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **断言哲学三档可靠性排序**：外置确定性验证 ≈ 代码化断言 > 内置 LLM 视觉判定；无世界状态可断言时才降档到 LLM 判定并明示风险档（`aiplus/agentic-books/AGENT-METHODOLOGY.md L236、L246`）。
- **judge 契约**：结构化模板＋regex 抽取＋失败默认判错＋**只回标量读数**（信息最小化）；qda 的 judge 实证只回汇总读数、黑盒差分攻击分辨力受噪声带限制（同上 `L236`）。
- **验证预算按风险分层**：Tier 1 静态全跑／Tier 2 功能每逻辑变更／Tier 3 对抗留给新认证路径、支付流、schema 变更、高信任边界——「对两行修复跑全套对抗不是严谨，是流程失准」（同上 `L236`）。
- **四条 v1.3–v1.6 回流教训（每条 ≥2 次独立实证升格）**：自写内容不豁免核实；判据全过不等于没缺陷；量值类预期不要手算；压缩提炼会悄悄改意思（≈ 写成 ＞、丢限定词、多出规范性词），验收要对源逐格对读（同上 `L236`）。
- **五级验证阶梯（按信号强度）**：L1 内在自评（最弱，confidently wrong 时信号本身就是错的）→L2 过程奖励→L3 判官模型→L4 外部工具（编译器/测试/数值复算，不服从模型的自信）→L5 形式验证（Lean 0-sorry/SymPy 恒等，p(漏检)→0 但形式规约最贵）；2607.07663 的实证规律：自改进强度沿此阶梯排列，自我确认循环等失败模式恰是违反层级的后果——**用 L1 信号驱动自改进＝让最不可靠的部件当裁判**（`work4ai/讲透宇宙/01-学/讲透Loop/03-验证的阶梯.md L22-L34`）。
- **Ralph Loop 是 L4 范式**：退出条件＝确定性测试全绿，且每轮重置上下文防 Context Rot——agent 无法通过「说服自己」过关（同上 `L39`）。
- **L5 的天花板是形式化成本**：开放性任务（研究/写作/产品判断）只能停在 L2-L3，阶梯顶层覆盖不到的地方就是人类必须留守的地方；本机 MATH_LOOP_ENGINE 五类 reward 全在 L4-L5 且「verified 条件＝≥2 类 reward 非零」是交叉验证，比单信号再稳一档（同上 `L116、L40、L121`）。
- **安全强制点四家四种位置**：deepseek-harness 在 prompt 之外的 pipeline；codex 在 OS 沙箱层（bwrap+seccomp/Seatbelt）；pi-mono 在扩展 tool_call 事件、无处理器即放行；qda 是 bwrap＋Landlock 两层墙但默认 `none` 不设防（digest：`aiplus/agentic-books/_kb/digest/audit-cross-compare.md L20`）。
- **四仓默认姿态盘点（反面锚）**：codex 环境变量默认全量继承且 ignore_default_excludes:true；dsh 网络不在沙箱词表＋全盘只读＋tool-web 默认开（Trifecta 三腿全开）；pi-mono 默认 fail-open；qda 默认隔离级别 none——**四个头部项目默认都不是最安全档**（`aiplus/agentic-books/AGENT-METHODOLOGY.md L198`）。
- **codex 的 D11 是否定性结论**：仓内无评测基准、只测 harness 不测模型效果、无可引锚（仓内无 eval/bench 命名的 crate）（digest：`_kb/digest/audit-cross-compare.md L22`）。
- **Claude Code 的防注入是系统性工程**：notification 声明＋包裹转义＋审批逐字引用＋READ-ONLY worker 清单，提示词层到工具层纵深防御；权限体系为三态/六模式/三沙箱实现、Hooks 33 事件双体系、遥测走 GrowthBook 数据飞轮（`work4ai/讲透宇宙/01-学/讲透ClaudeCode-REA/README.md L28-L29、L35、L47-L48`）。
- **评测仓现状**：L7 层 11 仓里只有 SkillSpector 有图谱（B 档），litellm/langfuse/mlflow/promptfoo/deepeval/ragas 等主流平台全部停在知识层（`STATS.md L38`、`LAYERS.md L146-L160`）。

## 2 · 关键仓（20 个，数据取自 REPOS.tsv）

筛选：`layer12=L7评测观测`（11 仓）∪ `hlayer7=L4评测Harness`（10 仓），去重后 21 仓按 ★ 取前 20（26★ 的 OpenRouterTeam/benchmark-harness 未入表）。

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| usestrix/strix | 75215 | C | 开源 LLM 可观测平台 | 仅 DeepWiki：讲透Agent/usestrix_strix |
| BerriAI/litellm | 63201 | C | 多供应商网关＋调用观测 | 仅 DeepWiki：讲透Agent/BerriAI_litellm |
| langfuse/langfuse | 37372 | C | LLM trace/评测平台 | 仅 DeepWiki：讲透Agent/langfuse_langfuse |
| vxcontrol/pentagi | 34053 | C | 自动化渗透测试 agent 平台 | 仅 DeepWiki：讲透Agent/vxcontrol_pentagi |
| mlflow/mlflow | 28789 | C | 实验追踪老牌平台 | 仅 DeepWiki：讲透Agent/mlflow_mlflow |
| promptfoo/promptfoo | 27119 | C | 提示词/红队评测工具 | 仅 DeepWiki：讲透Agent/promptfoo_promptfoo |
| NVIDIA/SkillSpector | 25738 | B | 英伟达技能评测观测 | 讲透NVIDIA/SkillSpector（图谱） |
| google-research/harness2 | 23619 | C | 谷歌评测 harness | 仅 DeepWiki：讲透google-research/harness2 |
| comet-ml/opik | 23375 | C | LLM 评测平台 | 仅 DeepWiki：讲透Agent/comet-ml_opik |
| openai/evals | 19736 | C | OpenAI 评测框架 | 仅 DeepWiki：讲透openai/evals |
| confident-ai/deepeval | 19468 | C | LLM 单元测试框架 | 仅 DeepWiki：讲透Agent/confident-ai_deepeval |
| vibrantlabsai/ragas | 16307 | C | RAG 评测库 | 仅 DeepWiki：讲透Agent/vibrantlabsai_ragas |
| EleutherAI/lm-evaluation-harness | 14462 | B | 社区标准模型评测 harness | 有图谱（12-10 回流，893/1262）；知识层 讲透Harness/EleutherAI_lm-evaluation-harness |
| Portkey-AI/gateway | 13376 | C | AI 网关（观测＋护栏） | 仅 DeepWiki：讲透Agent/Portkey-AI_gateway |
| SWE-bench/SWE-bench | 6181 | C | 软件工程 agent 基准 | 仅 DeepWiki：讲透Harness/SWE-bench_SWE-bench |
| stanford-crfm/helm | 2970 | C | 斯坦福全面评测框架 | 仅 DeepWiki：讲透Harness/stanford-crfm_helm |
| bigcode-project/bigcode-evaluation-harness | 1062 | C | 代码模型评测 harness | 仅 DeepWiki：讲透Harness/bigcode-project_bigcode-evaluation-harness |
| allenai/vla-evaluation-harness | 679 | C | VLA 模型评测 harness | 仅 DeepWiki：讲透allenai/vla-evaluation-harness |
| apodexai/AgentHarness | 464 | D | agent 评测 harness（仅克隆） | 仅知识层入口，未读 |
| ZubinGou/math-evaluation-harness | 279 | D | 数学评测 harness（仅克隆） | 仅知识层入口，未读 |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：怎么给 agent 定「完成」 | `讲透Loop/03-验证的阶梯.md` §二–§三 | 五级阶梯＋漏检复利定律，一章立框架 |
| 选型：评测平台选哪家 | 本页 §2 仓表＋`AGENT-METHODOLOGY.md §2 D11` | 先分清「评模型/评 prompt/评 agent 行为」三类需求 |
| 动手：写验收与 judge | 同上 D11 选定方案行（L236） | judge 契约＋分层验证＋四条回流教训全在一行内 |
| 深挖：四头部 harness 的安全实现 | `aiplus/agentic-books/audits/CROSS-COMPARE.md` D8 行 | 四家安全强制点并排＋锚回各卡 |
| 深挖：权限沙箱的工业实现 | `讲透ClaudeCode-REA/06-permissions.md`＋`07-hooks.md` | 三态/六模式/三沙箱＋33 事件逆向实证 |
| 学评测基准怎么批评 | `讲透Agent/讲透DeepResearch/README.md` 05 章条目 | 基准错位/顺序执行低效等基准批评素材 |
| 查某评测仓内部 | `讲透NVIDIA/SkillSpector/`（唯一图谱档） | L7 层唯一 B 档 |
| 复核本页类对比表的可信度 | `_kb/digest/audit-cross-compare.md` §怎么复核 | 100 锚复核三通道示范 |

## 4 · 未决与盲区

- **两条清单都无 A 档**：L7 评测观测 11 仓 0A1B10C（`STATS.md L38`）、L4评测Harness 10 仓 0A0B8C2D（同上 `L52`）——主流评测平台（litellm/langfuse/mlflow/promptfoo）本机均无源码级深读。
- **观测类仓全部停在 DeepWiki**：可观测结论（litellm/langfuse/opik）均为二手文档口径。
- **D8 的「四仓默认姿态」是 2026-11 快照**：四仓审计各有 HEAD 钉版（digest `_kb/digest/audit-cross-compare.md L18`），上游滚动后须重审。
- **反模式清单里的评价类坑只有方法论单一出处**：LLM 审 LLM、引用腐烂基准、关键词探测当守卫——出自 `AGENT-METHODOLOGY.md §4`，跨仓二次实证记录在 FEEDBACK 台账而非独立审计卡。
- **口径陷阱**：harness2/lm-evaluation-harness 这类「评测 harness」评的是模型不是 agent；agent 行为评测（SWE-bench 类）与模型评测混在一张表里，引用前先分口径。
- **两 D 档仓（AgentHarness/math-evaluation-harness）只有克隆**：本页对其无任何已读结论。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（`layer12=L7评测观测` ∪ `hlayer7=L4评测Harness`，去重 21 仓取前 20）、`STATS.md`（L38、L52）、`LAYERS.md`（L7 段 L146-L160）。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。本页 digest 锚两处，已标明。
- 转述声明：结论转述自上述源件，未重跑任何基准；D8 四仓姿态引自审计卡锚，未见 2026-12 复测。
