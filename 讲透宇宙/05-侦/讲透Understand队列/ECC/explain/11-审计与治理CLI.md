# 11 · 审计与治理 CLI——证据链治理、事实强制门与复制粘贴税

## 一、角色定位

ECC 的治理域由三层机器构成：**平台运营审计**（discussion-audit/platform-audit/operator-readiness-dashboard 三 CLI，把"发布准备好了吗"变成可重复计算的报告）、**运行时门禁**（gateguard-fact-force hook，工具调用前强制"先调查后动手"）、**事件持久化**（state-store 的 governance_events 表，migrations.js:93-105 建表+双列索引）。设计哲学一以贯之：治理不靠人自觉，靠可复核的证据断言——文档关键句是 marker，脚本检查 marker 存在，测试再检查脚本，三层互锁。本篇深入三审计与 gateguard 内部（05 篇已给五件套目录级速览，不重复）。

## 二、内部结构

**discussion-audit.js（350 行）是"多仓运营体检"**。DEFAULT_REPOS 冻结五仓（:13-19）：affaan-m/ECC、affaan-m/agentshield、affaan-m/JARVIS、ECC-Tools/ECC-Tools、ECC-Tools/ECC-website——审计对象是运营者整个仓群而非本仓。三项检查（:181-200）：discussion-fetch（gh 可用性）、discussion-maintainer-touch（需维护者回应数）、discussion-accepted-answers（可答而未标记接受数）；ready 判定即 top_actions 为空（:212），--exit-code 时未就绪退 2（:36/:335）。数据面走 lib/github-discussions.js（159 行，:55/:73 两个判定函数）。

**platform-audit.js（751 行）是证据链审计**。GitHub 侧 fetchGithubRepo（:340-374）用 `gh pr list --json`、`gh issue list --json` 拉开放队列并抓 DIRTY 状态 PR；本地侧 buildLocalEvidenceChecks（:423-494）七项 marker 断言，全用 includesAll 检查文档必须包含的字符串：package.json 必须暴露三条审计命令（:435-437）、roadmap 必须镜像 Linear 并含 ITO-44/ITO-59（:454）、供应链 runbook 必须点名 TanStack/Mini Shai-Hulud/node-ipc（:466）、发布证据必须含 "2568 passed"（:475）、operator dashboard 文档必须含七段固定标题（:481-489）。**文档即被审对象，句子即断言单元**。runGhJson（:244-260）有两个治理细节：ECC_GH_SHIM 可把 gh 换成 node 跑的确定性 shim（discussion-audit.test.js:149 实测消费），默认删除 GITHUB_TOKEN 防令牌泄给子进程（:258-260，--use-env-github-token 才显式保留）。

**operator-readiness-dashboard.js（1191 行）是三层里最厚的**：`require('./platform-audit')` 组合其报告（:7 与 :975-989），再叠加 18 项 buildRequirement（:744-936，实测 19 处调用减 1 处函数定义）。需求清单本身即运营路线图：public-pr-budget/public-issue-budget（各 20，:10-14）/repository-discussions/completion-dashboard（"Build ITO-44 completion dashboard into a repeatable command" :782-783）/ecc-preview-pack/hermes-specialized-skills/naming-and-plugin-publication/release-notes-and-notifications/owner-approval-packet/hypergrowth-command-center/release-video-suite/sponsor-partner-copy/agentshield-enterprise/ecc-tools-payments/legacy-work/linear-progress-sync/observability/self-supply-chain。判定逻辑同构：读 20 份文档（:628-647）做 marker 匹配，如 hypergrowth 必须含 "$1,728/mo" 与 "$10,000/mo"（:667-678）——连增长基线数字都是被审计的证据。

**gateguard-fact-force.js（971 行）是治理域最精巧的一件**。头部注释即宣言（:5-9）："Instead of asking 'are you sure?' (which LLMs always answer 'yes'), this hook demands concrete facts"——不问确认问事实。四道门：Edit/Write 首触拦截（:894-912，deny 后要求列 importers/受影响公共 API/数据 schema/逐字引用用户指令，editGateMsg :763-777）、MultiEdit 逐文件同判（:914-930）、破坏性 Bash（:795-807，要求列修改目标+一行回滚方案+引用指令）、例行 Bash 每会话一次（:809-820，要求一句话复述当前请求+该命令验证什么）。状态机制克制：~/.gateguard 会话文件、30 分钟超时（:38-39）、每文件只拦第一次（:904 isChecked 通过即放行——调查过就信任）、上限 500 条防膨胀（:43）。破坏性识别有层次：SQL 词族单正则（:55，drop table/delete from/truncate/dd if=，先剥引号串防 commit message 误报）、isDestructiveRm（:249）、isDestructiveGit（:311）——git push --force-with-lease 放行而裸 --force 拦截的区分在测试里钉死（gateguard-fact-force.test.js:250 与 :290，全文件 **107 个 test**，仓内测试密度最高的单文件）。失败哲学 fail-open：状态写不进就放行并警告（:196 测试钉版），配置错不崩工具（:60-65 注释）。豁免面：子代理免门（:900-902）、Claude settings 路径免检（:896）、只读 git 内省直通（:712/:934）。逃生口显式（:822-828）：ECC_GATEGUARD=off 或 ECC_DISABLED_HOOKS。挂载在 hooks.json:91-96，id `pre:edit-write:gateguard-fact-force`，经 run-with-flags.js 以 standard,strict 双档运行。

**复制粘贴副本族是这域的暗面**（实测）：`function runCommand` 定义 3 份——ecc.js:193、operator-readiness-dashboard.js:547、platform-audit.js:225，语义已漂移（dashboard 版失败返回 null :553-555，platform 版 throw :557-562）；`function parseArgs` 在 28 个顶层脚本+1 个 lib 各有私有实现（grep 实测 29 处），旗面各异（discussion-audit :57-65 的 exitCode/first/repos vs harness-audit :70-77 的 scope/root）。

## 三、外部连接

package.json 挂三条 npm 入口（:333/:335/:340）。测试四份共 136 用例（discussion 6/platform 9/dashboard 14/gateguard 107）。上游文档链：platform-value-loop.md 边界句被 tests/docs/platform-value-loop.test.js:77-90 断言（07 篇详述），platform-audit 又断言 dashboard 文档、dashboard 再断言 hypergrowth 文档——三层互相背书。governance_events 表（migrations.js:93-105）给 JS/Rust 两侧留事件持久化面。

## 四、数据流

运营者跑 `npm run operator:dashboard`：dashboard 内调 platform-audit 的 buildReport（:975-989）→ platform-audit 并行三路：inspectGit 查脏文件、buildGithubReport 经 runGhJson（shim 可替换/令牌默认剥离）拉五仓队列、buildLocalEvidenceChecks 读七份文档做 marker 匹配 → 结果回流 dashboard，buildRequirements 再读 20 份文档合成 18 项需求 → incompleteRequirements 非空则 ready:false 且 top_actions 列出 gap → markdown 渲染+可选 --exit-code 退 2。开发期另一条流：Claude 每次调 Edit/Write/Bash，hooks.json 先分发到 gateguard → 查会话状态文件 → 首触/破坏性则 deny 附事实清单 → 模型补事实后重试即放行。

## 五、设计决策

- **marker 断言链是"文档即代码"的激进版**：不解析结构只要求关键句在场。抗重构、零依赖；代价是句子改动即碎（"$1,728/mo" 换个写法就 fail），改文案须同步跑审计。
- **确定性测试三件套**：ECC_GH_SHIM 换 gh、--generated-at 固定时间戳（dashboard :36）、ECC_DISABLED_HOOKS 关钩——网络/时间/门禁全可注入，CI 可复现。- **gateguard 的"问事实不问确认"是对 LLM 心理学的工程回应**：确认问题必得到 yes，事实问题强迫一次真实调查——"The act of investigation creates awareness that self-evaluation never did"（:9）。首触即放行把打断成本压到每文件一次。
- **fail-open 是权衡而非疏忽**：治理挂掉不能挂掉开发（:60-65/:196），与安全钩子惯用的 fail-default-deny 相反——可用性排在门禁完备性前。
- **复制粘贴税可量化**：29 个 parseArgs+3 个 runCommand≈30 份私有 CLI 样板，是"每脚本零依赖可独立运行"路线的直接成本；修一个旗标解析 bug 要修 29 处。utils.js（fanIn 21）只沉淀纯函数，CLI 骨架从未抽取。

## 六、新人提示

改 docs/ 下治理类文档（roadmap/发布证据/供应链 runbook/dashboard）后必跑 `npm run platform:audit`——marker 缺失会让审计翻红。研究 gateguard 从测试文件入手最快（tests/hooks/gateguard-fact-force.test.js 107 案即 107 条行为规约，含 force-with-lease 特赦）。三个坑：①runCommand 三个副本语义不同，一个吞错一个抛错；②DEFAULT_REPOS 是五仓不是一仓，本地跑 discussion-audit 需 gh 对五仓有读权（或 --repo 覆盖）；③gateguard 会话状态在 ~/.gateguard，调试"为什么没拦"先看 30 分钟超时与 500 条上限，再查 ECC_GATEGUARD 是否被关。
