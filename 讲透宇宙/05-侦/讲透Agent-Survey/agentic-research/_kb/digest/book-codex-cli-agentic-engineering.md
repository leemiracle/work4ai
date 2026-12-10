---
unit: book-codex-cli-agentic-engineering
title: Codex CLI Agentic Engineering
type: book
source: books/codex-cli-agentic-engineering.md
level: 前沿
topics: [Codex CLI, harness engineering, AGENTS.md 一等工件, MCP 上下文税, hooks 生命周期, subagents 并行, token 成本经济学, SWE-bench 腐烂, 沙箱与注入, proof-of-work, 三人 pod]
related: [audit-codex, book-agentic-coding-claude-code, book-building-agentic-ai-systems, card-p1-claudecode-rea-harness, doc-agent-methodology]
---
# Codex CLI agentic 工程全书详解（32 章：配置→上下文→并行→成本→安全→harness 学科→三人 pod）
Daniel Vaughan（Leanpub 2026-05-24）960 页逐章精读卡，每章＝主旨／机制／批判／金句。全库体量最大、版本最敏感、数据最密的一件。

## 根本价值
把 Codex CLI 全部工程面钉在一条主线：**产出质量的决定变量是 harness 而非模型**（Ch31 学科化），有 93.3 万 agentic PR 的 MSR 实证支撑。独特资产＝结论章「诚实不确定清单」＋全书由 Codex CLI 写作、人任编辑层的自指披露；批判段点破版本流沙与三处跨章矛盾。

## 关键结论
- 中心论点（Ch31）：harness 是独立变量——同模型不同 harness 天差地别，LangChain 仅换中间件 Terminal Bench 第 30→5 名；「Agents aren't hard; the Harness is hard」（L946-947、L957）。
- 基准观（Ch4）：Verified 59.4% 最难子集测试有缺陷＋金补丁逐字复现＝Goodhart 化，「你不是在选模型，你是在配置 scaffold」（L83-85、L94）。
- AGENTS.md＝一等工件：32 KiB 拼接链静默截断、三层 T1/T2/T3 架构 57% 请求被路由；Ratchet 原则「每行都可追溯到一次具体失败」（L169-183、L382、L957）。
- MCP 上下文税：五服务器企业配置首条消息前吃约 55K token（200K 窗口 27%）；工具注解默认悲观「沉默即风险」（L275-276）。
- 上下文工程（Ch15）：token 随轮数二次增长；/compact 有损（压缩丢规则→agent 自主删邮件）；tool paradox＝工具 46 砍到 19 准确率反升 44%（L371、L375-384）。
- 成本（Ch17）：大头是累积历史不是输出；MSR 93.3 万 PR 浪费率 28.5%（弃审 38% 主导）；caching＋路由合计 92% 削减；双峰 ROI 中位仅 10-15%（L448-461）。
- CI/CD 裁决（Ch20）：「Pipeline design matters more than model selection」——代码级失败仅 22%；agent 符号中位存活 3 天 vs 人 34 天（L576、L580、L589）。
- 安全（Ch21）：三 OS 沙箱内核；deny_read 只在工具层、shell 可绕过；供应链五连案（TanStack 蠕虫携有效 SLSA L3 证明）（L596-613）。
- AI 评审（Ch24）：校准非替代；PR-MCI 45.4% agent PR「描述声称未实现变更」→描述从 diff 生成；跨模型对抗 2.75x／<$2；评审者与生成者分离（L707-719）。
- 收口（Ch32+Conclusion）：三人 pod（Why/How/Trust）；「Agents have capabilities; humans have roles」；诚实清单承认 eval 未解决（「LLM-as-judge is a proxy, not a solution」）（L979-995、L1010、L1023、L1047）。

## 去哪查
- L1-19 文首：全书脉络（6 Part／32 章／960 页）
- L21-76 Intro＋Ch1-3：「界面问题非模型能力」、五大设计决策、GPT-5.5 周更
- L77-162 Ch4-7：基准 Goodhart 化、竞品、token 燃烧、REPL vs exec
- L163-191 Ch8 AGENTS.md：三层架构、File Map、自托管
- L192-267 Ch9-11：审批旋钮/Guardian、JSONL 调试、推理档经济学
- L268-300 Ch12 MCP：三角色、写回四不变式、OAuth 2.1
- L301-368 Ch13-14：hooks 九事件＋skills 渐进披露／五层定制栈
- L369-404 Ch15 上下文：两阶段记忆、四类失败、SLUMP
- L405-440 Ch16 子代理：分解判据、MCP 进程泄漏、Metric Freedom
- L441-483 Ch17 成本：价格快照、团队测算、双峰 ROI
- L484-522 Ch18 编排：五模式、五大反模式、fork_turns 坑
- L523-555 Ch19 worktree：文件隔离 vs 运行时缺口
- L556-590 Ch20 CI/CD：三隔离旗标、自愈三级、MSR 五研究
- L591-628 Ch21 安全：沙箱内核、身份、MITM proxy
- L629-669 Ch22 企业：RBAC、onboarding、ROI 三指标
- L670-701 Ch23 测试：hermetic 三性质、过度 mocking、CR-bench
- L702-735 Ch24 评审：能力二分、checklist 效应、三级自治
- L736-836 Ch25-27：前端／Python／搜索领域配置
- L837-906 Ch28-29：迁移规划/批次门控、SDK 四原语/门控交接
- L907-940 Ch30 原语对照：六框架、六阶段启动、压缩环三征
- L941-973 Ch31 harness 学科：Symphony、proof-of-work、Ratchet
- L974-1001 Ch32 三人 pod：autonomy ladder、验证三层、五失败模式
- L1002-1050 Conclusion＋启示：两种 AI、诚实清单、工具自述、20 条启示
- 尾注（L1053）：页锚＝PDF 页码，与印刷页恒差 27

## 何时来查
- 问「Codex vs Claude Code 机制差异、迁移」→ 先读本 digest，再读 L849-854
- 问「成本测算、模型路由、token 治理」→ L445-468
- 问「harness 证据链、proof-of-work、Ratchet」→ L941-967
- 问「基准可信度、MSR 失败分类、评审实证」→ L83-94、L576-580、L707-719

## 局限与勘误
- 尾注（L1053）：页锚为 PDF 页码口径（恒差 27）；覆盖 Intro＋32 章＋Conclusion，跳过版权/索引/练习等非正文；源件未见「回执/验收记录」节。
- 版本流沙最大：快照 2026-05-24，大量 PR 编号与 alpha 特性；批判段自曝 draft PR 当既成事实（L924、L931、L964）与定价表自认流沙（L471）。
- 详解点破硬伤：三处跨章口径矛盾（deny_read 内核层 L657；PostToolUse matcher L859；hook 事件数 L929）；Ch28 示例脚本 set -e 下回滚是死代码（L858）；Ch29 旗舰示例门控只是注释（L896）。
- 证据链偏 OpenAI：造词→Symphony→FDE→Altman 自循环被点名（L963）；Elves 自主比、GB10 回本账判供方口径（L356、L475）。
