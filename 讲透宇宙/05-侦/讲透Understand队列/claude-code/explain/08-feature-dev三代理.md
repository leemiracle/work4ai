# 08 · feature-dev 三代理：120 行 markdown 指挥的波次编排，与"5 agents"口径勘误

> 定位：feature-dev 是 13 件官方插件中代理编排最重的一件——三个专职 agent（code-explorer / code-architect / code-reviewer）被一份七阶段命令文档按波次调度。本篇拆解这条编排链，顺带解剖 code-review 插件的六步管道与 pr-review-toolkit 的六 agent 族，并修正流传在 README 里的 "5 agents" 口径。

## 一、角色定位：工作流插件 vs 管道插件

feature-dev 回答"如何把模糊的功能想法变成已实现的功能"。全部智能分布在两处：`plugins/feature-dev/commands/feature-dev.md`（126 行阶段剧本）与 `plugins/feature-dev/agents/` 下三个代理定义。命令是导演，代理是演员——命令文件不写代码逻辑，只写"何时、以什么分工、并行几个"。

与之对照，code-review 插件（`plugins/code-review/commands/code-review.md`）没有静态 agent 文件，而是运行时按剧本临时起代理；pr-review-toolkit 则六个常驻 agent 各管一个垂直切面、由 `commands/review-pr.md` 按需点名。三件构成编排谱系的三个采样点：静态分工（feature-dev）、动态成军（code-review）、常备军+点名（pr-review-toolkit）。

## 二、内部结构：七阶段与三波并行

`feature-dev.md` 的七阶段：Phase 1 Discovery（`:20`）→ Phase 2 Codebase Exploration（`:36`）→ Phase 3 Clarifying Questions（`:57`）→ Phase 4 Architecture Design（`:73`）→ Phase 5 Implementation（`:85`）→ Phase 6 Quality Review（`:101`）→ Phase 7 Summary（`:113`）。三波代理并行发生在一头一尾夹着的两个中间段：

- **Phase 2**：`Launch 2-3 code-explorer agents in parallel`（`:41`），每个代理盯一个切面——相似功能、架构总览、用户体验等（`:43`），并要求代理"返回 5-10 个必读文件清单"（`:44`）。代理返回后，主对话**亲自读完这些文件**再进入下一阶段（`:52`）——这是该编排最值得学的设计：并行代理只负责定向，深度上下文仍由主线亲自构建。
- **Phase 4**：`Launch 2-3 code-architect agents in parallel with different focuses`（`:78`）——极简改动（最小 diff、最大化复用）、干净架构（可维护性、优雅抽象）、务实平衡（速度+质量）三条路线各出一版方案，主对话汇总后给出带理由的推荐并**等用户拍板**（`:80-81`）。
- **Phase 6**：`Launch 3 code-reviewer agents in parallel`（`:106`），分工固定三份：简洁性/DRY/优雅、bug/功能正确性、项目约定/抽象一致性。

三个代理的 frontmatter 配成一套颜色语义系统：code-explorer 是 `model: sonnet` + `color: yellow`（`agents/code-explorer.md:6-7`），code-architect 是 `sonnet` + `green`（`agents/code-architect.md:6-7`），code-reviewer 是 `sonnet` + `red`（`agents/code-reviewer.md:5-6`）——黄探索、绿生成、红审查，与 plugin-dev 的颜色语义表（`plugins/plugin-dev/agents/agent-creator.md:104-109`）完全同构。三者带统一 tools 白名单（Glob/Grep/LS/Read/NotebookRead/WebFetch/TodoWrite/WebSearch/KillShell/BashOutput，`code-explorer.md:4`）——全是只读工具加任务管理，没有 Edit/Write：探索设计阶段不落盘，写代码是 Phase 5 主线自己的事（`:91-97`）。这条"读代理写主线"的隔离是防失控的关键决策。

两处人工关卡拦腰截断：Phase 3 标注 `CRITICAL: ... DO NOT SKIP.`（`:61`），歧义整理成清单**等用户回答**（`:66-67`）；Phase 5 开头 `DO NOT START WITHOUT USER APPROVAL`（`:89`）。

## 三、外部连接：从"5 agents"勘误到六 agent 族

`plugins/README.md:17` 对 code-review 写着 "**Agents:** 5 parallel Sonnet agents for CLAUDE.md compliance, bug detection, historical context, PR history, and code comments"。对照 `code-review.md` 实际剧本，口径两处失实：

1. **数量**：并行审查 agent 是 4 个不是 5 个——`Launch 4 agents in parallel`（`:30`），Agents 1+2 审 CLAUDE.md 合规（`:32-33`），Agent 3/4 是两个 Opus bug agent（`:35-39`）。算前置步骤共 7 个代理（haiku 门禁 `:14-18`、haiku 找 CLAUDE.md 清单 `:24`、sonnet 摘要 `:28`）。
2. **模型**：4 个并行里一半是 Opus（`:35`、`:38`），Step 5 验证代理也是"bugs 用 Opus、CLAUDE.md 违规用 Sonnet"（`:55`）——"5 parallel Sonnet" 构成同样错。

README 描述的 historical context / PR history / code comments 三个职能在现行剧本里已不存在（`code-review/README.md:20-22` 给 Agent #4 的 "git blame/history" 职能同样滞后——现行是 "problems in the introduced code"）。

六步管道（`code-review.md:12-57`）是**高信号过滤器**：Step 4 只报三类（编译/解析必挂、逻辑必错、可引用原文的 CLAUDE.md 违规，`:41-44`），六类不报（预存在问题、linter 能查的、风格洁癖等，`:80-86`）；Step 5 每个 bug 再派验证代理复核（`:55`）；Step 6 滤掉未通过验证的（`:57`）。发评论 `--comment` 才动手（`:63-67`），inline comment 走 `create_inline_comment` 且 `confirmed: true`（`:71`），6 行以上结构性修复只描述不贴 suggestion block（`:74`），同一问题只发一条（`:77`）；代码链接格式精确到 full git sha、`#L4-7` 式区间、前后各一行上下文（`:103-109`）。

pr-review-toolkit 六 agent 族在 README 编号 1-6：comment-analyzer（`README.md:11`）、pr-test-analyzer（`:32`）、silent-failure-hunter（`:53`）、type-design-analyzer（`:74`）、code-reviewer（`:95`）、code-simplifier（`:116`）。`review-pr.md` 提供六 aspect：comments/tests/errors/types/code/simplify/all（`:18-24`），按改动定适用性——测试文件变了才请 pr-test-analyzer（`:40` 附近）。该族 `README.md:301` 写 "Project agents: `.claude/agents/` in **claude-cli-internal**"——内部仓库名泄漏进对外文档，坐实这套体系先在内部仓生长、后搬进开源仓的出身。

## 四、数据流：三次并行波 + 两次人工闸门

完整数据流：`$ARGUMENTS` 进入 Phase 1（`:24`）→ TodoWrite 建清单（`:27`）→ 波次一（explorer 2-3 并行，各返回结论+文件清单）→ 主线读文件（`:52`）→ Phase 3 汇总歧义问用户 → 波次二（architect 2-3 并行各出一版蓝图）→ 用户选定 → Phase 5 主线亲自实现（才动 Edit/Write）→ 波次三（reviewer 3 并行，`code-reviewer.md:33` 阈值 ≥80）→ 用户决定修不修（`:108`）→ Phase 7 总结。信息在"并行代理 → 主线综合 → 用户决策"间单向流动，代理之间不通信——跨代理整合全由主线完成，这是纯 markdown 能表达多代理系统的根本原因。

## 五、设计决策与批判

三个决策。其一，**读/写分离的代理权限**：三 agent 全无写工具，写动作只在主线获批后发生——工具白名单物理堵死"探索阶段顺手改代码"。其二，**竞争性方案生成**：Phase 4 让 2-3 个 architect 带不同价值观各出一版，天然对照实验，比单代理自评更能暴露 trade-off；代价是 token 翻倍，所以数量弹性。其三，**并行度与阶段解耦**：波次内并行、波次间串行，主线只在波次边界出现——126 行 markdown 表达一个多代理系统，无需调度代码。

批判点："5-10 key files"（`:44`）全靠模型自觉，无机制保证代理返回清单；Phase 6 reviewer 与 Phase 4 architect 无信息回流——选定方案不作为评审基准，"实现是否偏离架构"无人把关。code-review 的 Step 5 每个 bug 再起验证代理，大 PR 上是乘法开销——买到的是低误报（`:51` "False positives erode trust"），交易清楚。

## 六、新人提示

抄这套编排的最小骨架：一份带 `argument-hint` 的命令文档 + 三个带 tools 白名单的 agent 文件 + 命令里自然语言写明 "Launch N agents in parallel with different focuses"。三处坑：tools 行漏 TodoWrite 会让代理无法自我跟踪长任务；Phase 3 的"等用户"在 headless（`claude -p`）下直接跳过——feature-dev 无无人值守 fallback，别搬进 CI；两代 code-reviewer 同名（第 07 篇），同装两插件时点名建议用带插件前缀全名。验证并行是否生效，看会话日志里 Task 调用时间戳是否交叠。

📌 下一篇（09）进入 hookify：它把"编排行长"换成"规则引擎"——四个 Python 钩子执行器如何在零第三方依赖下跑起一个 markdown 规则系统。

✍️ 练习：把 feature-dev.md 的 Phase 2 改成单 explorer 版本，对同一功能描述各跑一次，对比最终方案差异——亲身感受竞争性探索的边际收益。
