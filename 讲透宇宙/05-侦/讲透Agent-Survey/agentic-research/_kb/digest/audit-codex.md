---
unit: audit-codex
title: openai/codex 架构审计
type: audit
source: audits/codex-AUDIT.md
level: 工程
topics: [Rust harness, app-server 协议, OS 沙箱, 审批管线, code-mode, 换模型降级链, rollout 持久化, hooks 信任闸, OpenAI Responses, Guardian 自动审查]
related: [audit-cross-compare, audit-pi-mono, book-codex-cli-agentic-engineering]
---
# openai/codex：多前端 Rust 编码 agent 的 D1–D14 全维审计
只读源码（HEAD 7219fd7，2026-09-30，shallow 克隆；2026-11-26 成稿）。给评估 Codex 可集成性／安全性、或研究「协议化前端＋OS 沙箱」范式的 agent 用；机制描述全回源码核实。

## 根本价值
审计对象是「单一内核 codex-core＋app-server 协议出入口」的多前端 Rust harness，四单里安全工程最重：沙箱多平台差异、审批升级闸、Secret 继承、hooks 信任闸逐条落到源码行。独特资产是「换模型降级链」——OpenAI 绑定程度（Responses-only、模型目录驱动、按 host 分级）拆成可诊断清单，非 OpenAI 后端接入前必读。

## 关键结论
- 定位：Codex 是 a coding agent from OpenAI that runs locally on your computer（README.md:1），剥壳后是以 codex-core 为内核、app-server 协议为统一出入口的多前端 Rust harness（L23）。
- 前端关系：TUI 不直接依赖 codex-core（L44）；Python SDK 走 schema 化的 app-server v2，TypeScript SDK 走带 experimental 前缀的 exec JSONL，稳定度不同（L59）。
- 体量与盲区：Rust 5,023 文件／197.6 万行，Cargo.lock 1,473 package，内嵌 V8 =150.4.0 供 code-mode（L69、L64）；提交活跃度/bus factor 未核实（shallow 仅 1 提交，L71、L4）。
- 沙箱强制在 OS 层：Linux bubblewrap＋seccomp、macOS Seatbelt、Windows restricted token，失败不回退（L118-120）；管完整性与网络、不管机密性——默认对 / 授予读、网络 Restricted（L123）。
- 机密性三缺口（P0）：环境变量默认 inherit: All，默认排除模式 *KEY*/*SECRET*/*TOKEN* 不生效（L129）；凭据默认明文写 CODEX_HOME/auth.json 且未发现默认读屏蔽（L132）；受信 hook 以登录 shell -lc 执行、运行期不经沙箱（L140）。
- 换模型降级链（最该先读）：WireApi 仅 Responses 一个变体、wire_api = "chat" 已移除（L169）；未知 slug 走 fallback——无 code mode、无多 agent、无补丁工具，远程压缩仅 OpenAI/Azure 生效（L170-171）；降级可经 model_catalog_json 自定义目录逐项声明逆转（L171）。
- 工具层与上下文解耦：六态 ToolExposure 暴露矩阵，延迟工具经 tool_search 按需发现（L107）；code-mode 下模型只见 exec/wait 两个工具，在无 Node 无文件系统无网络的 V8 isolate 里编排嵌套调用且仍过审批（L146、L149）。
- 审批与自动审查：审批嵌在执行管线，脱沙箱必重新过审、无旁路（L110-112）；Guardian 的 AutoReview 用 subagent 做风险决策，但审查者也是模型且默认 OpenAI 侧 slug（L111）。
- 记忆与会话：rollout JSONL＋SQLite 全量落盘（含工具输出），是 resume/fork 的基础（L153）；记忆检索是子串匹配、无向量语义（L155）；Phase 2 合并由模型子 agent 改写长期记忆，一次错误合并持久影响此后所有会话（L156）。
- 可行性与文档：直接采用前提＝平台满足沙箱（bwrap 且 x86_64/aarch64）＋部署前改掉三个默认值＋审批显式配置（L251-253）；仓内规则禁止在 docs/ 放用户文档、sandbox.md 是 3 行外链桩，一致性只能靠外部站点（L76）。

## 去哪查
- L1-6 文首：对象／shallow 限制／锚格式约定
- L8-16 状态行：六节完成勾选
- L19-60 §1.1–1.3：定位／架构依赖图／三前端与两 SDK 关系
- L61-80 §1.4–1.6：技术栈／体量数字／成熟度信号
- L82-113 §2.1–2.4：定位／loop 与协议事件／上下文压缩／工具与审批管线
- L114-135 §2.5–2.6：沙箱多平台差异／权限强制位置／Secret 处理
- L136-165 §2.7–2.10：MCP·skills·hooks·plugins／code-mode／memories／多 agent 与 thread
- L166-194 §2.11–2.14：模型层 OpenAI 绑定／app-server 协议与 SDK／可观测性／其余维度（D6/D9/D10/D11/D14）
- L195-210 §2.15：DeepWiki 旧文档与源码的 9 条版本差
- L213-242 §3 适合／不适合：两张表各 7 条场景
- L243-281 §4 可行性：直接采用前提与风险表／三条集成路径／学习参考五处
- L282-338 §5 改进方案 P0×3＋P1×4
- L339-363 P2×3：文档一致性／降级可见性／长事务补偿
- L364-384 附：横向对比速查表（D1–D14 各一格＋关键锚）
- L385-388 主会话补注：README.md 锚短名续引勘误

## 何时来查
- 问「codex 能否接非 OpenAI 模型／自建后端」→ L166-171（§2.11 降级链）＋L348-353（P2-2 降级不可见）
- 问「codex 的安全边界到底在哪」→ L114-135（沙箱＋Secret）＋L288-307（P0 三项改法）
- 问「怎么把 codex 集成进自己产品」→ L266-273（三条路径：协议／exec JSONL／Rust crate）
- 问「四单横向对比里 codex 的位置」→ L364-384 速查表，配合 audit-cross-compare

## 局限与勘误
- 审计边界（L4）：本地克隆 shallow（depth=1），提交历史／作者分布类指标无法取证，均标未核实；外部评测未核实（L192）。
- 未逐行通读 bwrap.rs 全部 3,050 行，「未发现凭据默认读屏蔽」的覆盖范围以此为限（L132）；DeepWiki 其余页面未逐一核对（L209）。
- 主会话补注（L385-388）：速查表 D1 的 README.md 锚被短名续引落到 codex-rs/core/README.md，照扫描件落地去读会读错文件，合并页 CROSS-COMPARE 已按仓根文件改正。
- 旧 DeepWiki 9 条版本差（L195-207）：hooks 14→12 事件、AskForApproval 位置漂移、Landlock 非 fallback 等——引旧 wiki 前先对照。
