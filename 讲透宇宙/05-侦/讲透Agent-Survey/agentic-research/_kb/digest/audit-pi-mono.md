---
unit: audit-pi-mono
title: badlogic/pi-mono 架构审计
type: audit
source: audits/pi-mono-AUDIT.md
level: 工程
topics: [agent harness, 极简内核, 扩展点设计, 安全默认值, AGENTS.md 协作律, 供应链纪律, JSONL 会话树, 43 provider, steering]
related: [audit-cross-compare, card-p6-local-harness-lessons, book-codex-cli-agentic-engineering]
---
# badlogic/pi-mono：极简可扩展 agent harness 的 D1–D14 全维审计
只读源码＋仓内 docs 对照（@db7971285，2026-11-26 成稿，不联网不构建）。给要在「内核库 vs 成品 CLI」间选型、或研究 harness 极简边界的 agent 用；每维都是「选择＋判断＋仓内行号锚」。

## 根本价值
审计对象是「内核只做模型调用循环＋工具执行，其余一律交扩展」的极端样本：6 文件内核、161 行 AGENTS.md、12 包两栈分立。把「不内置意味着什么」逐维摊开（安全默认值、重试/压缩归属层、多 agent 缺位），落到 P0–P2 改进排序与三档可行性判断；审计方法本身（短路径锚约定、文档漂移清单、未覆盖项如实标注）可当模板复用。

## 关键结论
- 定位：Pi 是 minimal, extensible agent harness that you can make your own，明确不内置 sub-agents 与 plan mode，功能靠扩展、skills、prompt templates 与 packages（L13）。
- 归属与人力：克隆地址 badlogic/pi-mono 是旧名，项目现居 earendil-works/pi（repository/npm scope/SECURITY 邮箱三证一致，高置信推断）；单作者占 56.6% 提交，bus factor 偏低（L15）。
- 架构事实：12 包 lockstep 在 1.6.1，CLI 栈（agent→coding-agent）与应用栈（chord→durable→env→p2/p3）几乎独立，唯一跨界是 evals（L17、L34）；agent 内核只依赖 ai+schema、零外部依赖（L34）。
- Loop 设计：runLoop 单文件状态机 952 行，含 steering/follow-up 双队列、工具声明增量 diff、length 截断守卫（L81）；内核零重试零压缩零持久化，重试（默认 3 次、基延迟 2000ms）与溢出恢复全在 coding-agent 层（L82）。
- 安全模型：无沙箱无内置审批，没有任何扩展监听 tool_call 时直接放行（fail-open）、有处理器则 fail-closed（L106）；bash 子进程继承完整环境、AGENTS.md 上下文文件不受 trust 门控，三者叠加使「在陌生仓库里跑 pi」成为最危险的默认用法（L106-107）。
- 模型层是项目最强面：43 provider 单一 stream API，失败写进 stopReason 而非抛错，换 provider 不动循环（L76）；风险＝目录发布后仍变（本地模型列表由远端决定）、凭据明文 auth.json、默认向 OpenRouter/NVIDIA NIM/OpenCode 发 pi 归因头（L77）。
- 会话与压缩：JSONL 树 v3（每条 entry 带 id/parentId，天然支持 fork），压缩阈值 reserveTokens 16384、保留最近 20000 tokens（L91）；chars/4 的 token 估算对 CJK 是低估，中文长会话更常触发溢出重试（L92）。
- AGENTS.md 协作律可整体搬走：reviewer 报告齐了再统一汇总、多会话只提交本会话文件禁 git add -A、供应链精确版本＋--ignore-scripts＋锁文件闸（L115）。
- 可行性终判：当内核库加自选扩展用，可行；作为默认安全的企业产品直接铺开不可行，除非把 §5 的 P0 三项做完——bash 默认无超时、零审批默认放行、bash 子进程继承全部环境变量（L201、L209-211）。
- 文档一致性高：权限模型四处自述逐条回源码成立（L147）；另有 6 条轻漂移，如 README 包表缺 5 包、称内部包版本区间而源码精确锁 1.6.1（L140-141）。

## 去哪查
- L1-7 文首约定：审计对象/方法/短路径锚约定/审计边界
- L9-63 §1 项目画像：定位/归属/12 包依赖图/技术栈/各包体量表/成熟度信号/文档漂移
- L69-107 D1–D8：定位边界/模型层/Loop/工具层/记忆持久化/规划/多 agent/安全权限
- L109-136 D9–D14：数据底座（不涉及）/开发流程与 AGENTS.md/评测（文档 uplift）/零框架选型/部署运维/落地形态
- L138-147 文档与源码版本差：全量 6 条＋「一致项」单列
- L149-170 适合/不适合场景：适合 6 条（嵌入自有产品最贴合）／不适合 7 条
- L172-201 可行性评估：三个判断＋六维风险清单表＋总结论
- L203-226 改进方案：P0×3（默认暴露面）/P1×5（结构性）/P2×4（卫生）
- L228-249 附：横向对比速查表（D1–D14 各一格＋关键锚）
- L251-265 附：未覆盖项清单（chord/durable/env/tui 等未深读）
- L267-271 主会话补注：两条锚勘误（短名续引落错文件）

## 何时来查
- 问「pi-mono 值不值得引入／怎么集成」→ L172-201 三判断与风险表，再 L203-226 看 P0 改法
- 问「极简 harness 内核该含什么、不含什么」→ L13＋L79-83（D3），配 L91-92（D5）看重试压缩归属
- 问「agent 安全默认值／审批钩子放哪层」→ L104-107（D8）＋L207-211（P0 改法）
- 问「四单横向对比里 pi 的位置」→ L228-249 速查表，配合 audit-cross-compare

## 局限与勘误
- 审计边界（L7、L251-265）：只读源码与仓内文档，未联网、未构建、未跑测试；chord（320 个源文件）、durable、env、tui、schema、telemetry 等只读 README 或只核依赖与体量；跨会话长期记忆未发现内置实现但未做全仓穷尽搜索（L265）。
- 主会话补注两条锚勘误（L267-271）：compaction.ts 实际在 core/compaction/ 子目录，短路径约定漏写例外但非坏锚（L269）；速查表 D1 的 README.md 锚被短名续引落到 packages/durable/README.md，照扫描件落地去读会读错文件，合并页 CROSS-COMPARE 已按仓根文件改正（L271）。
- 归属 earendil-works/pi 是高置信推断，离线无法验证 GitHub 301（L15）；体量与提交数为 find/wc/git shortlog 实测口径（L38、L15）。
