---
unit: audit-deepseek-harness
title: deepseek-harness 架构审计
type: audit
source: audits/deepseek-harness-AUDIT.md
level: 工程
topics: [全插件架构, Cordis 运行时, capability seam, 会话日志, Landlock 沙箱, Lethal Trifecta, 压缩漏斗, 事件矩阵, profile 组合, 测试哲学]
related: [audit-cross-compare, audit-pi-mono, audit-qda]
---
# deepseek-harness（dsh）：全插件 Cordis 运行时的 D1–D14 全维审计
只读源码（HEAD 8bd073392e，0.2.2-alpha.3，2026-11-26 成稿）。给研究「一切皆插件」架构、或评估 dsh 可用性的 agent 用；每维＝选择（源码锚）→对照→判定。

## 根本价值
审计对象是 DeepSeek 官方开源的通用 agent harness：TypeScript「全插件」Cordis 运行时，无特权内核可补丁。独特价值：①「模型可见⟺已记录」立为架构规则并进测试，可重放日志的参考实现；②109 ctx 键／36 seam 接缝图谱全是生成物并进门禁，抽象成本显式管理；③D8 把 Lethal Trifecta 三腿默认全开拆到源码行，安全评估最锋利。

## 关键结论
- 定位：dsh 是「全插件」Cordis 运行时——模型适配器、工具注册表、会话日志乃至 agent 循环都是可替换插件，There is no privileged core to patch（L14）；产品形态是「启动器 + profile 组合」，SDK 与 ACP 都是 profile 非独立可执行（L14）。
- 接缝图谱：核心主干 62 个 Role=core 的 ctx 键，agentLoop 是 109 键中唯一的 bundle 角色（L63）；能力接缝 36 个 Role=seam，按 Service Definition／Provider／Consumer 三角色定义（L64）。
- 「模型可见⟺已记录」：请求由 session.deriveMessages() 从日志派生并深冻结（L138）；但 llm/stream 监听者可以 yield your own chunks to short-circuit 自行调模型，规则约束循环不管任意插件——设计内缺口（L139）。
- Lethal Trifecta 三腿默认全开：全盘只读（Landlock readOnly /）、tool-web 默认开且 fetch: true、网络不在沙箱词表内、bwrap 参数无 --unshare-net（L173）；默认 workspace-write 以会话 cwd 为可写根，在家目录启动可写范围就是整个家目录（L171）。
- 循环无预算：六个包 grep maxSteps/maxTurns/stepBudget/turnBudget 零命中，并行工具上限常量 10（L142）；llm-retry 的 always 模式重试到成功或取消，每次重试都是另一次计费请求（L133）。
- 压缩分级漏斗：spill→tool-result-pruner→image-offload→compaction-basic 先无损后有损（L141）；阈值 min(W×0.8, W−O−65,536)、保留 16%，自述 no corpus-backed guidance，four characters per token 低估 CJK（L141）。
- 多 agent 上下文隔离：spawn 是 own session, own system prompt, zero parent context（L164）；子会话审批策略被钉成 never（L165）；编排靠确定性外壳（入口全部工具化），没有 agent 间自由对话（L166）。
- 测试哲学可搬：验证世界不验自报——对 agent 自身输出的关键词探针会让作弊 agent 通过（L187）；覆盖率门禁 per-file 100%（L188）；守卫要先红（L187）。
- 可行性：直接采用有条件可行——目标目录启动＋自叠逐命令策略＋钉 tag（L242）；库集成推荐进程外（SDK 在 stdio 跑 JSON-RPC），内部包当库 import 被禁（L250、L254）。
- 成熟度：pre-stable 是明文政策（AGENTS.md:7），未经安全审计不得视为 production-ready（L101）；会话格式 V4 已 finalized，数据比 API 稳（L100）。

## 去哪查
- L1-6 文首：对象／方法限制
- L10-65 §1.1–1.2：全插件定位／三层架构图
- L66-85 §1.3–1.4：请求旅程五步／技术栈表
- L86-96 §1.5：体量数字表（109 ctx 键／370 包）
- L97-118 §1.6：成熟度＋旧知识产物 8 条版本差
- L119-167 §2 D1–D6：定位／模型／Loop／工具管线／记忆／规划
- L168-212 §2 D7–D14：多 agent／安全（最重）／数据底座／流程／评测／选型／运维／形态
- L213-235 §3 适合／不适合：6 适合＋7 不适合，各带边界反转
- L236-293 §4 可行性：采用前提／进程外集成／五个可迁走设计／风险表／未核实项
- L294-341 §5 改进方案：P0×3（权限面／凭据解耦／预算熔断）＋P1×4＋P2×3
- L342-360 横向对比速查表（D1–D14 各一格）
- L361-369 验收批注：篇幅口径／211 锚扫描／读时留意四条
- L370-373 主会话补注：D14 锚短名续引勘误

## 何时来查
- 问「dsh 能否无人值守上线」→ L168-179（D8）＋L298-322（P0 必做）
- 问「可重放会话日志怎么设计」→ L66-72（请求旅程）＋L138-140（派生与崩溃语义）
- 问「全插件/seam 架构的抽象成本」→ L62-64（三层读法）＋L199-200（单实现接缝是预付成本）
- 问「四单横向对比里 dsh 的位置」→ L342-360 速查表，配合 audit-cross-compare

## 局限与勘误
- §4.5 未核实清单（L292）：启动后真实工具数（静态约 31）、适配器内部有无熔断、Windows 与 macOS 沙箱未执行、Typert 网关／Python SDK 内部／LSP·browser-use 包族未覆盖。
- 验收批注「读时留意」（L367）：结论只对 HEAD 8bd073392e（2026-11-03）成立；§1.6 版本差表以旧知识产物对当前源码，读旧 ONBOARDING 以此为准；plugin_manager 已改判「已要求 danger-full-access 或逐次审批，风险收窄为无来源清单」，勿沿用旧说法。
- 主会话补注（L373）：速查表 D14 的 AGENTS.md 锚被短名续引落到 benchmarks/AGENTS.md，照扫描件读会错文件，CROSS-COMPARE 已按仓根改正。
- 作者占比前三 50.2% 未剔除 bot，bus factor 判断带此保留（L282）。
