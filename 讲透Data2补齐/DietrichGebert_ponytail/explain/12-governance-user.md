# 12 · 治理与用户面：把基准写进宪法、把发布做到免 token

> 锚定范围：`.github/CONTRIBUTING.md`、`.github/workflows/test.yml`+`publish.yml`、`INSTALL.md`（240 行）、`after-install.md`（22 行）、`examples/`（12 篇）、`i18n/`（四译本）、`docs/agent-portability.md`（62 行）

## 一、角色定位

前 11 篇覆盖了规则、宿主适配与测量；本篇的五个对象回答剩下两个问题：**怎么管住变化**（治理）与**怎么让新用户进门**（用户面）。

治理侧的核心是 `.github/CONTRIBUTING.md`——它把 10/11 篇的基准体系升格为合并门槛：规则集的任何改动必须附带三臂基准证明，否则 PR 直接关闭。配套的 CI 双流水线（test.yml 双语言守卫+publish.yml 免 token 发布）把同样的纪律自动化。用户面则是三层漏斗：`docs/agent-portability.md` 是架构宣言（36 行宿主适配矩阵，图谱实测 21 条 documents 边指向被记载的适配文件）；`INSTALL.md` 240 行 22 节覆盖全部宿主的安装差异；`examples/` 12 篇「无技能 vs 有技能」真实输出对照是懒阶梯的可读证据册；`i18n/` 四译本（es/ja/ko/zh-CN，各 230 行对根 README 231 行逐节同构）把入口国际化。

## 二、内部结构

**CONTRIBUTING 三段式**：第一段「New skills come from me」——新技能不接受 PR，只收 issue（单一作者维护规则集的一致性）；第二段「Changes to the ruleset need a benchmark」是全文档的牙齿——规则集范围明确列举（`skills/`、`AGENTS.md`、七份规则拷贝目录、`.openclaw/skills/` 及一切改变 agent 所闻的文件），合并条件是三臂同任务同模型对比：baseline（无 ponytail）/current（main）/your change，PR 须展示「你的改动应该产生差异的一个任务+数字证明它确实如此」与「一个可能被破坏的既有任务+数字证明它没有」（原文加注：新规则常与旧规则打架），且**每臂至少 6 runs**、注明模型。文档原话："Without that, the PR gets closed, however good the idea is." 并附完整复现命令——`PONYTAIL_PLUGIN_DIR` 分别指向 main checkout 与分支各跑一遍、`--runs 6`，任务不在 tasks.py 就补上 good/bad 参考实现让 `--selftest` 证明评分器抓得到差异。第三段「Everything else」：hooks/安装器/适配器/文档修复无需基准，但过 `npm test`+两守卫脚本；技能改动后须重新生成 `.openclaw/`（build-openclaw-skills.js），ClawHub 发布走 publish-openclaw-skills.js。

**CI 双流水线**：`test.yml`（07 篇已拆）是双语言环境——Node 22（L18-20）+Python 3.12 与 pandas（L22-27，供 correctness 检查 spawn），串起两守卫、全量 npm test、agentic selftest 四道闸；`publish.yml` 仅在 `v*` tag 推送或手动触发时运行，先 `uses: ./.github/workflows/test.yml` 复用整条测试线（test.yml 声明了 `workflow_call` 入口正是为此），再进发布 job——权限块只加 `id-token: write`，注释钉死两条关键事实：OIDC trusted publishing 需要 npm≥11.5.1 而 Node 22 自带 npm 10（故先 `npm install -g npm@11.5.1`），以及 "No token: id-token: write above lets npm authenticate via OIDC, and provenance is attached automatically"——发布无长期凭据、来源证明自动附加。

**INSTALL.md 22 节**（1 标题+21 个 `##` 节）：从 Claude Code 到 Codex/Copilot CLI/pi/Kimi/omp/OpenCode/Gemini/Qoder/Antigravity/Hermes/CodeWhale/Devin/OpenClaw/Grok/Goose/Cursor 各宿主一节，加 Settings、Skills CLI、Other agents（rules file only，教通用宿主直接拷规则）、Uninstall。`after-install.md` 22 行是 Hermes 专属装机后页：`hermes plugins enable ponytail`、共享网关须用 slash-command 访问控制把 `/ponytail` 限制给可信用户（runtime mode 是进程局部的）、六命令与 `ponytail:` 技能前缀清单。

**examples/ 与 i18n/**：examples/README.md 头部声明「Real model output, verbatim from benchmark runs」——同一模型（Claude Haiku 4.5, temperature 1）同一任务的无技能/有技能输出逐字并列，源是 `benchmarks/output.json`，五篇基准任务的 LOC 对照表（email 75→3、debounce 116→10、csv 20→3、countdown 267→9、rate-limit 128→10）直接可见；另六篇示范平台内建替代手写（structuredClone、dialog 元素、Intl.NumberFormat、IntersectionObserver 等）。i18n 四译本各 230 行与根 README 231 行逐节同构（徽章/战果/之前之后/原理/安装/命令/FAQ/Star 历史），中文版标语「他一言不发。他写一行。它能跑。」。

## 三、外部连接

`docs/agent-portability.md` 是图谱的枢纽文档之一：实测发出 **21 条 documents 边**，指向它逐一记载的适配物——六份 plugin manifest（.claude-plugin/.codex-plugin/.devin-plugin/.github/plugin/.kimi-plugin/.qoder-plugin）、三份 marketplace.json、五份规则拷贝（.cursor/.windsurf/.clinerules/.kiro/.agents 经 AGENTS.md）、Hermes 入口 `__init__.py`、OpenClaw 生成技能、gemini-extension.json、根 plugin.json/plugin.yaml、OpenCode 插件、Cursor hooks 双件。矩阵 36 行宿主从全插件档（Claude Code/Codex：会话激活+模式追踪+命令+状态栏）到指令档（AGENTS.md 拷贝）分层，多数行带「Verified with 版本号」（CodeBuddy CLI 2.161.2、Goose 1.53.0、Kilo 7.8.3、Kimi 2.1.1、Cline 3.0.68、Qwen 0.24.7、dsh 0.2.0-rc.2 等）——适配声明皆有实证版本。

用户面的链条：根 README（头条数字）→ INSTALL.md（装）→ examples/（看效果）→ i18n/（读母语）；治理面的链条：CONTRIBUTING → benchmarks/agentic/run.py（跑三臂）→ test.yml（CI 守卫）→ publish.yml（tag 发布）。`commands/ponytail-gain.toml` 与 `skills/ponytail-gain/SKILL.md` 都 documents 边指向 10-07 报告——gain 命令把头条战果变成用户可调的「实测收益榜」。

## 四、数据流

一次规则集 PR 的治理数据流：贡献者改规则 → 本地 `node scripts/check-rule-copies.js` 同步拷贝 → 按 CONTRIBUTING 命令跑三臂六 runs（baseline 与 main 各一次、分支一次）→ PR 附数字与任务说明 → CI test.yml 跑四道闸 → 维护者审「差异任务改善+破坏任务无恙」双证据 → 合并 → 发版时 bump 七版本文件、打 `v*` tag → publish.yml 复用测试线后以 OIDC 身份 `npm publish`（无 token 泄露面），provenance 自动附到包上。用户侧数据流：新用户从 README/i18n 进入 → INSTALL 按宿主装（多数一行命令）→ Hermes 用户多读 after-install 的安全提示 → examples/ 提供留存所需的「眼见为实」。

## 五、设计决策

**把基准升格为准入制。** 提示词工程的通病是规则改动凭感觉；本仓把「同任务同模型三臂≥6 runs」写死在 CONTRIBUTING，且要求正反双任务证据（该好的变好+不该坏的不坏）。这条规则与 11 篇的报告链互为因果：报告链提供了「规则改动可被测量」的先例（Ponytail 5 每条改动都配对跑），CONTRIBUTING 把先例变成制度。Ponytail 5 的 -53% 头条正是这套制度运转一整个开发周期的产物。

**免 token 发布是安全姿势不是炫技。** OIDC trusted publishing 消灭了 npm token 这一长期凭据的泄露面（供应链攻击的经典入口），provenance 自动附加让包来源可验证；代价只是「npm≥11.5.1 与 Node 22 自带 npm 10 不匹配」这一行注释解决的版本坑。CI 用 workflow_call 复用测试线则保证发布路径与 PR 路径跑的是同一条测试——不会出现「CI 绿但发布的是没测过的东西」。

**适配声明的实证纪律。** agent-portability 矩阵不写「应该兼容」，写「Verified with X.Y.Z」；连 CodeBuddy 会丢弃 SubagentStart 输出、Cursor 云端 agent 无 sessionStart 这类负面契约都记入行内。36 行矩阵+21 条 documents 边让这份文档成为「架构即目录」的样本：读表即知每个文件为哪个宿主存在。

**examples 的反营销立场。** 头部自注「These are not hand-written. Reproduce them yourself」并给出复现命令——对照集不是宣传册是可复现实验记录的展览窗，与 11 篇的诚实化立场一脉相承。

## 六、新人提示

1. 想改规则文本，先读 CONTRIBUTING 第二段再动手：三臂六 runs 是硬门槛，「好想法」不豁免；本地先把 check-rule-copies 与两守卫跑绿再提 PR。
2. 发版 checklist：七版本文件同 bump（check-versions 本地验证）→ tag `vX.Y.Z` 推送 → publish.yml 自动接管；tag 名与版本不一致会被守卫在 CI 拦下。
3. 给新宿主做适配，先读 agent-portability.md 末尾的 Adapter Rule（「Keep adapters thin」）：能指skills/hooks 就指向共享物，别复制逻辑；适配完成后在矩阵行补「Verified with 版本」。
4. INSTALL 22 节按宿主查阅即可，别通读；通用宿主走「Other agents (rules file only)」节拷 AGENTS.md 就能用，只是没有档位切换。
5. i18n 译本与根 README 是手工同步的镜像——改 README 头条数字或章节时记得四译本同步，否则矩阵里最显眼的漂移会出现在国际用户的入口页。
