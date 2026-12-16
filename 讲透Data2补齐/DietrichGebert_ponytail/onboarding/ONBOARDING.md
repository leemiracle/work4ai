# Ponytail ONBOARDING

> DietrichGebert/ponytail v5.3.3 · 193913★ · commit 96608e07 · 图谱 268n/398e/12 层/16 步 tour · 行号锚经源码核实 2026-11-23

## 1. 定位

**一份提示词长成的多宿主插件产品。** README.md:146 自述"Ponytail is one prompt… Everything else… loads that prompt"——除提示词外一切都是"装载"。

内核是懒资深开发者模式："最好的代码是没写的代码"（AGENTS.md:3）。两条正交轴：**实现六级阶梯**（不写→复用仓内→标准库→已装依赖→单行→最小实现，AGENTS.md:11-18），有意简化须留 `shortcut:` 注释（:28）；**强度三档** lite/full(默认)/ultra（SKILL.md:46-52）——阶梯管"怎么实现"，档位管"管多宽"。正本双轨：SKILL.md（52 行）是运行时事实源，AGENTS.md（32 行）是精简宪法，钉死永不削减项（信任边界校验/防数据丢失/安全/无障碍/用户要求，:30）。

头条：Ponytail 5 相对无 skill 代码 -53%/token -45%/成本 -26%/时间 -41%，98% 高风险逻辑带测试（对照 68%），585 会话终检（benchmarks/results/2026-10-07-agentic.md:23：39 任务×5 次×三臂）。

## 2. 架构总览

一句话：**canonical 规则（skills/ + AGENTS.md 七副本）→ hooks 共享内核执行 → 命令双平台 + 宿主清单矩阵，铺到约 20 个宿主**（总地图 docs/agent-portability.md）。

图谱 12 层归并：门面分发（L01/02/08/12，INSTALL 22 节安装矩阵+十份清单+发行线）→运行时引擎（L03/04）→band 看板（L05）→规则命令本体（L06/07）+外围 Hermes/Pi（L09）与基准（L10/11）。

依赖枢纽：ponytail-config.js fanIn=9 全仓最高、AGENTS.md fanIn=10、tasks.py fanOut=17。manifest 深浅悬殊：plugin.yaml 22 行最全（Hermes，钩子/命令/技能 L5-21 全列）；根 opencode.json 仅 $schema 空壳（插件启用在宿主侧）；根 plugin.json 仅 `{"name":"ponytail"}`——是 Grok 占位（agent-portability.md:15）。

## 3. 目录地图

```
AGENTS.md(32行)    精简宪法，七拷贝母本
skills/            六技能（ponytail 主星心 + review/audit/debt/gain/help）
hooks/             config(175) instructions(98) runtime(182) activate(201)
                   mode-tracker(216) subagent(94) map(111) band-import(274)
                   + statusline.{sh,ps1} + band/ 五件 + 5 份 *-hooks.json
commands/ + .opencode/command/   六对命令双平台逐字分发（toml ≡ md）
.agents/rules/ 等  规则七副本（.clinerules .cursor .windsurf .qoder .kiro .github）
.opencode/plugins/ OpenCode 入口；__init__.py(228)+pi-extension/ Hermes/Pi 两栖线
scripts/ 守卫；benchmarks/ 代码+报告；examples/ 12 篇；tests/ 22 套件
```

## 4. 核心子系统

**4.1 hooks 共享内核**。ponytail-config.js 是依赖枢纽：normalizeMode 双轨——RUNTIME_MODES 4 值（:18）管会话运行档，VALID_MODES 5 值多一个 review（:17）管配置合法性（review 非会话档 #736、不可作默认 #377）；默认档三级解析 PONYTAIL_DEFAULT_MODE → config.json（XDG/APPDATA 路径 :54-65）→ 'full'（:80-105）。ponytail-instructions.js 的 getPonytailInstructions（:77）是唯一注入文本出口：剥 frontmatter 后按行过滤——强度表行（:22）与必须带引号的 worked example 行（:32，#571 引号坑，Hermes 版同步修 __init__.py:78）；读不到回退内嵌同款文案。

**4.2 生命周期三钩子**（claude-codex-hooks.json：SessionStart L3/SubagentStart L16/UserPromptSubmit L28）。activate：写 `.ponytail-active` 标志+注入隐藏上下文（"statusline reads this" 链 activate.js:6 注释自证），附挂 map.js（3 秒 fail-open :63-71），compaction 保持活档（:176-193）。mode-tracker：三前缀 `/^[/@$]ponytail/`（:51）拆档位、`default <mode>` 持久化（:67-77）、`band [on|off|import]`（:81-104）、两句英文整句停用（config.js:40-43）；`band import` 以 **detached spawn** 后台跑 band-import.js（:86），独立于 hook 退出存活。subagent：SessionStart 上下文不进子线程（#252 :4-6），MATCHER 正则在 vm.runInNewContext 100ms 沙箱跑防回溯炸弹（#658 :74），失败全 fail-open。

**4.3 宿主适配**。runtime.js 环境指纹序贯判五宿主（:20-33）；标志双轨写（:60-66）：共享标志供状态栏+项目 sha256 目录隔离并发会话（#662/#809）；writeHookOutput（:110-168）抹平五宿主 stdout 方言（Codex 忌 systemMessage #605 等）。宿主三形态：hooks 全功能；程序化（Hermes 双钩子 __init__.py:213-214；Pi 会话树恢复）；instruction-only 七目录仅静态规则。CodeBuddy 丢弃 SubagentStart 输出（agent-portability.md:14）；Qoder 无 SessionStart 由 UserPromptSubmit 每轮重注；Cursor 常开规则不可改只回通知（#817）。

**4.4 band 看板**。register.tsx 记账：会话开始 git grep 建复用基线（:201-214），tool.call 做定义级 diff（:254-290），turn.complete 找"已删仍被调用"的悬空调用者（:313-325）后 upsert 进 ~/.config/ponytail/band/<project>.csv。命令挂载**只挑 clear/resume/branch 三个**（:231）——挂全会给其它插件命令打 "ponytail+<plugin>:" 前缀污染输出（:227-229 注释自证）。分层：board.ts 管解析与渲染（RFC 4180 CSV :34-35 + 自包含 HTML 无服务器）；metrics.ts 是纯函数工具集并反向复用 board 的 duration/elapsed/fmtTokens（:3-6）。两侧共享同一套 SKIP_DIR/SKIP_FILE 跳过正则（metrics.ts:8 注释 "Same skip rules as ponytail-map.js"，:13 shortcut 自认漏嵌套定义）。band-import.js 按价目表（:16-24）扫历史 JSONL 回填。

**4.5 规则星心与命令分发**。.agents/rules/ponytail.md 是通用正本：与 .clinerules/.qoder/.windsurf/.github/copilot-instructions 逐字节一致（diff 实证），.cursor/.kiro 仅差 frontmatter。check-rule-copies.js:20-31 断言七副本剥壳后与 AGENTS.md 一致，SKILL.md 改用 10 条短语金丝雀（:42-55）；check-versions.js 钉死七文件同版本（v4.8.0 全量滞留旧版事故，#260/#262）。命令六对双平台逐字分发：toml 与 md 的 description/正文 diff 核实一致，仅占位符方言不同（`{{args}}` vs `$ARGUMENTS`）。

## 5. 数据流：/ponytail ultra 的生命周期

命令流：/ponytail ultra → UserPromptSubmit（claude-codex-hooks.json:28-52）→ mode-tracker 解析命中（:51）→ setMode 双轨写旗标（runtime.js:60-66）→ 对 Codex/Cursor 等无命令宿主连确认带整套新档规则集输出（:140-148），文本出自 getPonytailInstructions 读 SKILL.md 按档过滤。旁路：关掉用整句短语；子代理 SubagentStart 补注入；OpenCode 走 ponytail.mjs（createRequire 桥回 CJS 内核 :24-29，模式持久化 XDG :31-35）。

记账链独立：每 turn → register 快照 → metrics.upsertCsv（:287-290）→ board.html 随每行重建（register.tsx:184-190）。activate 写→statusline/band 读的标志文件是跨进程通信唯一媒介（ultra 档琥珀色 173）。

## 6. 设计决策

- **拷贝可以，漂移不可以**：不用 symlink（git 检出与 Windows 不可靠），逐字拷贝+守卫断言；改规则协议：SKILL.md→金丝雀逼同步 AGENTS.md→副本 diff 逼同步七处；OpenClaw 同理由脚本生成+新鲜度测试把关。
- **正则而非解析器**：map.js/metrics.ts 定义抽取全正则，shortcut: 注释自认局限（map.js:9-10）——shortcut 约定是规则集的 dogfooding。
- **hook 永不阻塞**：全部 hook 有 stdin 兜底+ref'd 1000ms fallback（Windows 吞 stdin 时 unref'd 永不触发 #443/#790，mode-tracker.js:198-216 权威出处）。
- **变更必须带测量**：CONTRIBUTING.md:25-29 钉死规则变更须附每臂≥6 runs 基准否则 PR 关闭；caveman 臂 vendored 自 MIT 项目隔离变量（promptfooconfig.yaml:8）；错误报告不删只标注 SUPERSEDED。

## 7. 上手路径

① README.md:146 → SKILL.md（52 行）→ AGENTS.md（32 行）建心智模型；② 四份 manifest → agent-portability.md 全表；③ 共享内核 config → instructions → 三 hook → runtime（约 1000 行读完核心）；④ register → metrics → board 记账线；⑤ diff 六对 toml/md+跑 check-rule-copies.js；⑥ results/ 按日期正读（06-12→06-17 事故→06-18 重建→10-07 终检），examples/ 的 267→9 行倒计时是压缩比之王；⑦ 改动走守卫同步链+双平台同步+tests/ 22 套件，基准先 `run.py --selftest`。

## 8. 坑与勘误

1. **06-17 报告 SUPERSEDED 不可引用**："~4% LOC 优势" 是 SessionStart hook 污染所有 arm baseline 的测量假象（:1-7 钉版），06-18 重跑后 over-build 陷阱任务真实 -60~-94%。头条引 06-18 或 10-07。
2. **成本结论有宿主边界**：-26% 是 Claude 口径；OpenAI 推理模型反转（gpt-5.4-mini +26%、gpt-5.5 +39%，2026-06-17-cost-verification.md:14-16）。
3. **06-15/06-16 工具已被 #1042 删除**：benchmark-local.py/robustness-audit.js 等五脚本与配置（需 checkout 旧 commit 复跑）；现役入口 benchmarks/agentic/run.py。
4. **examples 数据源不存在**：examples/README.md:5 声称 source benchmarks/output.json，该文件不在仓（promptfoo 产物未提交）。
5. **tasks.py import 边是夹具假象**：AST 实测 51 处 import 全在三引号种子字符串内（如 RENAME_SEED :885-902），真实顶层依赖仅 :23-24 两行 stdlib。
6. **三臂不是独立文件**：yagni/yagni-oneliner/ponytail2 是 run.py:35-44 ARMS 内联定义（ponytail2 由 env 指向候选插件）；文件臂仅 SKILL.md 与 arms/caveman-SKILL.md，另有 brief/concise 易漏。
7. **三评判通道分工不可混**：judge 评过度工程、complete 防"stub 赢 LOC"（complete.py:1-10）、answer 评回复质量（READER 盲读+GRADER 对照 diff 双调，answer.py:1-15）。
8. **tour 勘误：无中文别名**——命令匹配仅 `/^[/@$]ponytail/`（mode-tracker.js:51），自然语仅两句英文整句（config.js:41-42）。
9. **薄壳清单**：根 plugin.json 是 Grok 占位；opencode.json 空壳；.openclaw/skills/ 生成物勿手编；.env.example 仅 ANTHROPIC_API_KEY，跑 gemini/gpt 需自补。
