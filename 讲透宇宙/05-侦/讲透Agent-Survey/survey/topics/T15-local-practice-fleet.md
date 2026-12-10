# T15 · 本机实战自建 agent 与舰队运维（agent 知识分册）

> **一句话定位**：自己造的 agent 系统（UNITS.tsv 记 7 个 selfbuilt 单元）＋把它们跑起来的运维纪律。资产两本宪法——harness-engineering 元规则（MR-0~MR-8）与 agent-methodology 四层体系（D1-D14）——加 FEEDBACK 回流账本；舰队侧 agent 线 201 仓×12 层与 harness 线 80 仓×7 层均已收官，understand 轮 2026-12-07 开工在跑。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **七个自建单元全景**（`UNITS.tsv L84-L89、L99`，kind=selfbuilt 现算）：dsh 六成员家族（agent／kernel／llm／rl／rust／universal）、cs-ai-agent（AI×CS 深度研究系统，math-agent 二代）、hpc-agent（高性能计算 agent，harness 元规则溯源所在）、math-agent（数学发现系统：免费定理工厂＋verify-first）、impersonator（端云模仿游戏）、mx-perf（沐曦 C500 性能优化，KDA／QDA 契约＋独立 judge）、agentbook 实验（四模型横评：诚实度分化等）。
- **世界观两条铁律**：MR-0.1 能力≠可靠性——benchmark 分数≠真实任务完成率，同一模型裸跑 vs 配好 harness 产出有质变（Opus 4.5：$9 失败→$200 三 agent 成功）；MR-0.3 诊断循环——每次失败归因到五层之一（任务规范/上下文供给/执行环境/验证反馈/状态管理），修那一层重跑，**禁止笼统说「模型不行」**（`~/.claude/skills/harness-engineering/SKILL.md L14-L16`）。
- **知识层宪法**：MR-1.1 不在仓库的知识＝不存在——agent 输入只有系统提示、仓库文件、工具输出三样（同上 `L21`）；MR-3.1/3.2 交接纪律——「下班」前必写 PROGRESS.md＋DECISIONS.md＋git 检查点，重建成本≤3 分钟是关键指标（好进度记录减少 60-80% 会话启动诊断时间）（同上 `L36-L37`）。
- **执行控制四条**：WIP=1 默认（「少做但做完」＞「多做但做半」）；功能清单三元组＝（行为描述，验证命令，状态）且**状态转移由 harness 门控、agent 不能自改**；完成判定外部化——三层终止校验静态→运行时→端到端，跳层＝未完成；生成/评估分离——「你的人里必须有一个不信你的」（同上 `L43-L47`）。
- **Loop 与 Graph 层**：loop 三要素＝目标＋验证方式＋停止条件，停止判断必须独立（不能让写代码的模型自评「做完没」）（同上 `L68`）；编排税——开 agent 便宜、关 loop 贵，审阅带宽是唯一天花板，「你就是你的 agent 们的 GIL」（同上 `L80`）；形状不是承重墙，可重放／可观测／可恢复才是（同上 `L81`）。
- **方法论四层体系**：L0 素材层（15 书卡/14 项目卡/4 审计/2 论文）→L1 主文档 AGENT-METHODOLOGY（只读）→L2 skill（路由器＋速查）→L3 回流层（FEEDBACK）——问题性质第 0 步先过 `natural-dialectics/problem-routing.md` §6，再查本 skill 的维度路由表（`~/.claude/skills/agent-methodology/SKILL.md L8、L17` 起）。
- **回流协议钉版**：任何线发现新教训即追加一行；**二次实证才升格为方法论条款、一次否定即降级并保留退役记录**；教训身份只认类型列显式引用（「再证 行 N」）——`D\d+`、`P\d+ #N` 只是落点线索（`aiplus/agentic-books/FEEDBACK.md L3、L5`）；账本现况 TOT=48｜待证=28｜已升格=20｜已退役=0（`aiplus/agentic-books/FEEDBACK-PROMOTE.md L8`）。
- **账本里的运维教训样本**：auto 权限分类器限流当日连挡 Write/Agent/SendMessage/Bash 五次、等 45s 重试即过，且 Read/Grep 等只读工具不走分类器（`FEEDBACK.md L11`）；任务书必须先落盘再派（transcript 会随压缩丢失原文）（同上 `L10`）；台账时刻必须取自 date/mtime/transcript 时间戳不得估写（同上 `L18`，`L20` 再证）。
- **agent 线舰队规模**：GitHub API 实时扫描 2691 去重仓→人工精选 201 仓×12 层（star/许可/最近提交 2026-11-13）；实况＝软链 91＋克隆 108＋tarball 快照 2（`aiplus/agent/README.md L3、L5`）；收官终态 201/201 就位、DeepWiki 179/179（TRUE_100×177＋repo-docs 兜底×1＋跨组引用×22）（`aiplus/agent/PROGRESS.md L62、L64`）。
- **harness 线平行收官**：80 仓×7 层（L1 AgentHarness×24／L2 DSH 生态×15／L3 方法论×12…）；harness 三义钉版＝Agent 运行时脚手架／LLM 评测框架／harness.io CI-CD 平台，按用户裁定分层收录（`aiplus/harness/PROGRESS.md L7、L20`）；终态克隆 62/63、DeepWiki 有效 67/80（TRUE_100×48＋exists×19）＋NOT_INDEXED 13 落放弃清单，死机恢复轮补记（同上 `L27-L28`）。
- **understand 轮在跑（本页数据截止时）**：2026-12-07 用户令开工，首仓＝HKUDS/nanobot（完整克隆核对后 ff 到上游 20893e4c、裁剪后 697 文件/39 批/44 工人单元）；队列真源＝`agent-repos/deepwiki-batch/a-tier-queue.tsv`（264 仓：DONE 119／DOING 6／待办 139），本线不另建队列（`aiplus/agent/PROGRESS.md L78、L81-L82`）。
- **impersonator 一句话战果**：端侧（13 节点沐曦 GPU 小模型）冒充云端（智谱 glm-5.3 家族）→在本地需求上反超→任务接管率持续上升；设计宪法在 docs/DESIGN.md（三层赢法/A+C+B 架构/论文映射谱系五问）（`aiplus/impersonator/README.md L3、L5`）。
- **许可与维护风险速记（选仓先看）**：AGPL/GPL 传染系 11 仓（skyvern/firecrawl/cherry-studio/chatbox/ToolJet/AgentGPT/MaxKB 等）；无许可证 7（camel-ai/owl、anthropics/claude-code、daytona 等，默认保留全部权利）；已归档 10（含 Flowise/AgentGPT/UI-TARS-desktop/daytona）；停更超 2 年 2（`aiplus/agent/README.md L295-L298`）。

## 2 · 关键自建单元（7 个，数据取自 UNITS.tsv）

筛选：`UNITS.tsv` 第 2 列 `kind=selfbuilt` 现算 7 行（本页不用 REPOS.tsv 仓表）。

| 单元 | 定位（照 UNITS.tsv title） | 资产落点 |
|---|---|---|
| self-dsh-family | 自建 deepseek harness 家族（agent／kernel／llm／rl／rust／universal 六成员） | w4ai:deepseek-universal-harness |
| self-cs-ai-agent | 自建 cs-ai-agent（AI×CS 深度研究 agent 系统，math-agent 二代） | repos:agent-repos/repo/cs-ai-agent |
| self-hpc-agent | 自建 hpc-agent（高性能计算 agent；harness 元规则溯源所在） | repos:agent-repos/repo/hpc-agent |
| self-math-agent | 自建 math-agent（数学发现系统：免费定理工厂＋verify-first） | repos:agent-repos/repo/math-agent |
| self-impersonator | 自建 impersonator 端云模仿游戏（图灵／Searle 驱动端云路由） | aiplus:impersonator/README.md |
| self-mx-perf | 自建 mx-perf 沐曦 C500 性能优化 agent（KDA／QDA 契约＋独立 judge） | aiplus:mx-perf/PROGRESS.md |
| self-agentbook-experiments | ai-agent-book × zhipu-coding 实验总报告（四模型横评：诚实度分化等） | repos:agent-repos/repo/agent/awesome-agents/agentbook-experiments-zhipu-coding/REPORT.md |

深度口径：本表为自建项目单元（非克隆仓），无 ★／深度档；进度与细节见各落点文件。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 搭自己的 agent／写 CLAUDE.md／组织项目 | `~/.claude/skills/harness-engineering/SKILL.md`（MR-0~MR-8 全集） | 宪法级元规则，含操作化四条款 |
| agent 选型／设计／查反模式 | `~/.claude/skills/agent-methodology/SKILL.md` 路由表 | 问题→维度→落点一行直达 |
| 回流一条新教训 | `aiplus/agentic-books/FEEDBACK.md` 头部协议＋`FEEDBACK-PROMOTE.md` | 记法钉版＋升格候选工单制 |
| 跑长任务／编排多 agent | harness-engineering §七 Loop＋§八 Graph | 三要素/六原语/编排税/图五判据 |
| 查 agent 线 201 仓某仓归属 | `aiplus/agent/README.md` 十二层分类表 | 层/slug/star/许可全表可查 |
| 接手 understand 轮 | `aiplus/agent/PROGRESS.md` 末节（L78 起） | nanobot 断点＋队列真源指针 |
| 复刻端云模仿实验 | `aiplus/impersonator/README.md`＋`docs/DESIGN.md` | CLI 命令＋设计宪法齐备 |
| 选开源仓前查许可风险 | `aiplus/agent/README.md` L293-L298 许可速记 | AGPL/无许可/归档/停更四类清单 |

## 4 · 未决与盲区

- **自建单元缺统一进度源**：UNITS.tsv 只有 id/title/path 三样；cs-ai-agent／hpc-agent／math-agent／mx-perf／dsh 家族／agentbook 的现状与战果不在本页白名单源件内（源件未说明），要细节须进各落点仓读各自的 PROGRESS。
- **FEEDBACK 48 条中 28 条仍待证**：单次实证未升格（`FEEDBACK-PROMOTE.md L8`）——引用账本教训前先看状态列。
- **understand 轮开工即断点**：nanobot 在跑、OpenHarness 批 22/23 未落、HKUDS 线五仓未开（`aiplus/agent/PROGRESS.md L82-L83`）——本页「有图谱 35／无 166」的口径随时会被推进改写。
- **harness 线两处尾巴**：尾仓 dsh-web DEFERRED（上游活但全通道拉取失败）；DeepWiki NOT_INDEXED 13 仓只有放弃清单（`aiplus/harness/PROGRESS.md L27-L28`）。
- **impersonator README 是薄壳**：883 字节，三层赢法/账本细节全在 docs/DESIGN.md 与 PROGRESS.md，本页只锚了定位行。
- **舰队并发与成本红线不在本页源件**：账户级并发上限／禁跑窗等运维规则见全局记忆与 settings，本页白名单源件未覆盖（源件未说明）。

## 5 · 口径

- 本页仓表来源：`UNITS.tsv` 第 2 列 `kind=selfbuilt` 现算 7 行（L84-L89、L99），定位列照抄 title；其余数字来源：`aiplus/agent/README.md`、`aiplus/agent/PROGRESS.md`、`aiplus/harness/PROGRESS.md`、`aiplus/impersonator/README.md`、`FEEDBACK.md`、`FEEDBACK-PROMOTE.md`、两个 SKILL.md。
- 锚的写法：源件锚 `<路径> L起-止`；`~/.claude/skills/` 下 SKILL.md 属本机实战线白名单源件。本页未用 digest 锚。
- 转述声明：结论转述自上述源件；七个自建单元除 impersonator／agent 线／harness 线外，细节未回源核（源件未说明处已标注）。
