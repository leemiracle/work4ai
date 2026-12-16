# 讲透 claw-code（队列 #13 · 采纳线：图谱/onboard/explain 由 f22 线完成，本线补能力卡）

> ultraworkers/claw-code · Claude Code 开源复刻：Rust 内核（11 crate workspace）+ Python 移植层（大半为 TS 归档占位桩）· 194,966★ · 仓 `/usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/claw-code` @08106b0c（2026-08-16）。
> **Tai-e 协议第 7 例**：understand-queue 线 2026-11-23 开工前查盘，发现 f22 线已于 2026-11-22 22:21 finalize 图谱并落齐 onboard/explain → 本线**采纳免重做**，只做独立抽验+补能力卡两件（补漏令必过关卡）。

## 全链状态

| 环节 | 状态 | 产物位置（**本目录只存能力卡，其余是指针**） |
|---|---|---|
| deepwiki | ✅ TRUE_100（35 页，全层级对账 2026-11-19） | `讲透宇宙/05-侦/讲透AI-10K/ultraworkers__claw-code/deepwiki/` |
| understand 图谱 | ✅ 1880n/3041e/16 层/16 步 tour，validate-report 0 issues 0 warnings；meta analyzedFiles 276，fingerprints 276@08106b0c | 仓内 `.understand-anything/knowledge-graph.json`（mtime 2026-11-22 22:21） |
| onboarding | ✅ 10448B 8 节 | `讲透Data2补齐/ultraworkers_claw-code/onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇（6514–11240B/篇） | `讲透Data2补齐/ultraworkers_claw-code/explain/01-12`（总索引 `…/README.md`，十条勘误） |
| 能力卡（本线） | ✅ CAPABILITY 29 条（a7/b6/c5/d5/e7）+ 9/10 直列 6 + 8/10 留档 7 | 本目录 `CAPABILITY.md` / `CAPABILITY-SKILL-CANDIDATES.md` |

节点构成（现场计数）：function 1091 / class 508 / file 193 / config 47 / document 33 / service 8；边：contains 1604 / exports 810 / imports 315 / calls 90 / documents 74 / depends_on 60 / related 38 / tested_by 19 / configures 18 / implements 7 / deploys 4 / inherits 1 / triggers 1。

## 本线独立抽验（2026-11-23）

口径：对 f22 的 README 十条勘误、ONBOARDING 与 explain 12 篇里的行号锚做现场 `sed -n`/`grep -n` 复核，**130+ 行级锚 / 28 个文件全中**。核出两处计数/归位错误（见下），其余采纳。

## 本线对 f22 产物的勘误（已升华为 CAPABILITY d4「纠错的双向验证」）

1. **内建工具数 55 非 12**（explain 08/10 两篇）：`rust/crates/tools/src/lib.rs:484-1346` `mvp_tool_specs()` 863 行、`grep -c 'name:'` = **55 条 ToolSpec**（24 DangerFullAccess / 24 ReadOnly / 7 WorkspaceWrite）；分派 match `:1374-1498` 约 50 臂。863 行÷12 的密度异常即复查信号。
2. **README#10 / explain 09 tip5 对批 17 回执的"纠错"本身查错了文件**：批 17 回执的"五 git 工具 ToolSpec L1271-1331"基本正确——真身在 `rust/crates/tools/src/lib.rs:1270-1346`（GitStatus spec 起于 `:1270`，分派五臂 `:1493-1497`）；写手只查了 `commands/src/lib.rs:1227-1333`（同 crate 名下另一份 `lib.rs`，该区间是 `slash_name` 映射表）且用 `GIT_TOOLS` 常量名全仓 grep 零命中就判"不可复现"，随后把真身归到 claw-analog 的 snake_case `git_diff/git_log`——**两者是并存的两套实现，不是"真身在 X"**。
3. **explain 10 "七件挂 ReadOnly"→8 件**：`claw-analog/src/lib.rs:870-881` `build_policy` 九条 with_tool_requirement = 8 ReadOnly + write_file WorkspaceWrite。

## 阅读顺序建议

ONBOARDING（8 节）→ explain 07（sandbox/permission，本仓最值得学的部分）→ 06（plugins 契约收窄）→ 03（session 存储）→ CAPABILITY.md → 与 `讲透ClaudeCode-REA/06 权限沙箱`、`10 上下文持久化` 两册对读（黑盒观察 vs 可读实现）。
