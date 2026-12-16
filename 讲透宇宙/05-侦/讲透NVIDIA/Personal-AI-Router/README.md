# 讲透 NVIDIA Personal-AI-Router（PAIR）

> 仓库：`/usr-data/data2/repos/agent-repos/NVIDIA/Personal-AI-Router`（NVIDIA/Personal-AI-Router，图谱基线 commit `937cf6c9`）。
> 产品定位：把局域网内多台机器的本地推理引擎（Ollama / LM Studio）组织成可路由的"个人 AI 网络"——Electron 桌面 + 12 个 Go 服务二进制 + 终端 TUI。

## 产物状态表

| 产物 | 状态 | 说明 |
| --- | --- | --- |
| understand 图谱 | ✅ 完成 | 仓内 `.understand-anything/knowledge-graph.json`：**4921 节点 / 7274 边 / 14 层 / 15 步 tour**，validator 0 issues 0 warnings，fingerprints 1066 文件 @ 937cf6c9 |
| onboarding | ✅ 完成 | `onboarding/ONBOARDING.md`：8 节，汉字 5061 / 不计空格字符 17390，**唯一行号锚 58** |
| explain ×5 | ✅ 完成 | `explain/01~05`，六节结构全 6/6，每篇不计空格字符 2938-3637、唯一锚 12-35（合计 127 锚） |
| deepwiki | — 未做 | 本仓不在 DeepWiki 收录计划内（NVIDIA org 长尾），图谱+onboard+explain 即全量知识基座 |
| 字数口径 | 钉版 | "不计空格总字符"为验收口径（汉字口径另注）；explain 每篇落在 2900-3700 字符区间 |

explain 索引：

| 篇 | 主题 | 覆盖层 |
| --- | --- | --- |
| 01-broker.md | nvpair-ui-broker 枢纽与服务拓扑（broker.go 3600 行解剖） | L04-L08 |
| 02-proxy.md | nvpair-proxy 数据通路（handleHTTP 九步、端口反转、两班倒监听） | L06 |
| 03-desktop.md | Electron 四层与 service-bridge（modular-state 2634 行 + supervisor 2247 行） | L12-L14 |
| 04-tui-kaizen.md | nvpair-tui 终端界面与 kaizen-ui 组件体系（62 组件卡） | L10/L13 |
| 05-eap-noob-discovery.md | eap-noob（RFC 9140）与节点发现观测群 | L07/L09 |

## 勘误清单（全部源码实证，2026-11-12 @ 937cf6c9）

1. **"17 个 Go 微服务"是模块数不是服务数**。全仓 `find -name go.mod` = **17 个模块**：`services/` 下 15（12 个 nvpair-* 二进制 + `shared/` + `tests/` + `eap-noob/`）加 `scripts/collectlogs/`、`scripts/inference-dispatcher/`。真正构建为服务的二进制是 **12 个**（`services/readme.md` "This tree builds twelve Go binaries"；`services/build.sh:95-110` 的 `[idx/12]` 计数自证），broker 监督其中 **10 个 worker**（`services/nvpair-ui-broker/README.md:18` "The broker supervises **ten** worker subprocesses"），eap-noob 无 main 是纯库。
2. **17 个 Go 模块全部无域名前缀**：`module nvpair-proxy` / `module eapnoob` / `module tests` / `module collectlogs`，无一走 `github.com/...` 标准路径，跨模块依赖靠 `replace nvpair-shared => ../shared` 本地指向。后果：标准 import 解析工具对这类命名大面积失败——图谱阶段 scanner 的 batchImportData 基本为空，**783 条 Go+TS imports 边由 worker 从源码重扫补齐**（Go 按模块名→目录对照表、TS 按 tsconfig 别名）。
3. **`docs/architecture.mdx:726` "All 13 executables" 与 build.sh 矛盾**：build.sh 实际 12 个 `build_subbinary` 调用，readme 亦称 twelve——"13 executables" 为文档滑误（引用时以 build.sh/versions.json 为准，versions.json 的 `components` 恰 12 项）。
4. **handleHTTP 实测约 790 行非 778**：`services/nvpair-proxy/proxy.go:1149` 起，至 `resolveCandidates`（`:1940`）前无其他顶层函数，函数体跨 L1149-1939。任务书"778 行"按函数边界不成立（可能按注释块起算）。
5. **kaizen-ui 组件参考 62 个非 60**：`.agents/skills/kaizen-ui/references/components/` 实测 62 个 md（Accordion.md 到 VerticalNav.md）。且这些 md 在图谱中按 **document 节点**建模（L02 Agent 协作层），不是 file 代码节点——按类型过滤检索时别漏。
6. **.cursor 规则 27 条 + 钩子另算**：`.cursor/rules/*.mdc` 恰 27 条（`system-architecture.mdc` 247 行 `alwaysApply: true`）；`.cursor/hooks/` 下另有 2 个**执行钩子**（`enforce-commit-signoff.js` DCO 强制、`session-start.js`），属代码非规则，不计入 27。
7. **Swift 是三个文件且系手工注入图谱**：`desktop/native/PrivilegedHelper/main.swift`（防火墙规则，`networkedBinaries` 7 项——stdio-only 的 broker/node-settings/manual-nodes/job-scheduler 不给规则；`legacyNetworkedBinaries` 只回收旧名 `ollama-proxy`/`lmstudio-proxy` 授权）+ `HelperControl/main.swift` + `Shared/HelperProtocol.swift`。tree-sitter 对 Swift 全盲，三文件节点为手工注入。该清单与 `desktop/src/shared/constants/modular-binaries.ts:42` 的 `needsFirewallAccess` 由 `npm run service-contracts:check`（`desktop/package.json:34`）双端机器校验。
8. **两个"settings"不是一个东西**：`nvpair-node-settings` 是每节点偏好 KV 库（`settings/*` 命名空间）；引擎的启停/端口配置在 broker 的 `services/nvpair-ui-broker/enginesettings.go`（742 行）+ engine-manager 的 `desiredstate.go`（用户开/关期望持久化，跨关机经 RPC 恢复）两处协同。命名极易混淆。
9. **"渲染层轮询 node-info"不成立**：轮询者是 **Electron 主进程**（`desktop/src/electron/service-bridge/node-info-poller.ts`，462 行，健康节点每 2s、连续失败退避 4/8/16/30s）——渲染层从不直连后端，这是主进程的例外直连。`docs/architecture.mdx:283-289` 原文即如此。
10. **standalone 模式 Ollama proxy 默认 11435 非 11434**：`services/readme.md:24-26`——11434 是 broker 下且端口空闲时才占用的 Ollama 兼容门面端口；单独跑 proxy 落 11435。把"11434=PAIR"当无条件命题会踩空。
11. **scheduler 不是数据面组件**：`services/nvpair-job-scheduler/spec.md` §1 明示"never talks to the proxies directly"、own no socket、无持久状态；排序经 broker 三步中转（喂事件→rank→推序）。把它画进推理流量路径的图都是错的。
12. **节点遥测明文无鉴权是设计而非遗漏**：`docs/architecture.mdx:158-164` 明文列出权衡——node-info（:14318）被定位为最低敏感面、消费方含非集群成员，保持明文 HTTP；后果（同子网可读硬件信息）文档直说。别把它当 bug 报。

## 快速上手

新人从 `onboarding/ONBOARDING.md` 进；按子系统深读 `explain/01-05`；行号锚全部可在仓内直接 `文件:行号` 验证。图谱交互入口：仓内 `.understand-anything/knowledge-graph.json`（14 层从"仓库治理"到"desktop 共享契约"自底向上，15 步 tour 即推荐阅读序）。
