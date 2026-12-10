# different-ai/openwork（仓一页）

> ★ 24320 · 深度 C · 图谱 — 节点／— 边 · 知识层 102 页 · 克隆 shallow
> **一句话定位**：local-first AI agent 工作台——桌面客户端（apps/desktop）+文件系统后端服务器（apps/server）+Den 企业控制平面（ee/）三件套，编排开源 agent 平台 **OpenCode**；定位是 Claude Cowork/Codex 类专有工作台的可扩展开源替代（deepwiki/1-overview.md L32）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **三种运行形态一套代码**：Desktop Direct（Electron 壳+React 前端+内嵌 server sidecar 直操作本地文件）、Self-Hosted（openwork-server 独立 HTTP/CLI 服务）、Cloud Enterprise Den（den-api 控制平面+den-web 仪表盘+Inference Gateway）——个人桌面到企业多云的连续谱（deepwiki/1-overview.md L71-73）
- **server-consumption-first 设计原则**：客户端 UI 与底层执行引擎、server sidecar 分离——UI 经 HTTP/SSE API 消费服务器，桌面/自托管/云共用同一服务面（deepwiki/1-overview.md L81、L100-101）
- **双许可结构清晰**：核心平台与桌面应用 MIT，Den 企业部分（ee/）Source-Available——开源与商业化边界写在目录上（deepwiki/1-overview.md L35）
- **agent 平台编排而非自研循环**：服务器执行环调用 OpenCode Engine SDK——工作台与 agent 引擎解耦的样本（deepwiki/1-overview.md L102）

## 2 · 关键机制
- **Desktop Direct 内嵌 sidecar**：Electron 主进程（electron/main.mjs）拉起并内嵌 server CLI（cli.ts），sidecar 直连本地文件（deepwiki/1-overview.md L64-65、L71）
- **策略同步链**：openwork-server 与 Den 控制平面（den-api）同步策略，云编排服务经 Inference Gateway 路由推理——「企业治理下放到本地执行」是本页的引申概括（deepwiki/1-overview.md L103-104）
- **monorepo 包分工**：apps/app（React UI）、apps/desktop（Electron 壳）、apps/server（openwork-server）、ee/apps/{den-api,den-web,gateway}（企业侧）——lockfile 为 pnpm-lock.yaml+各包独立 package.json（deepwiki/1-overview.md L15-19、L58-L73、L92-98）
- **国际化全量翻译**：translated_readmes/ 含日/简中/繁中等多语言 README，10 章专述翻译系统与新增语言流程（deepwiki/1-overview.md L23-26；deepwiki/10-internationalization.md）
- **agent 配置原生接入**：.opencode/opencode.json 在源文件清单中——仓自身即用 OpenCode 生态的 agent 配置开发（deepwiki/1-overview.md L11）
- **故障排查分域成章**：11 章 troubleshooting 按桌面与引擎/云认证连接/MCP 与连接器三域分册（deepwiki/11-troubleshooting.md 系）

## 3 · 已知问题与边界
- **本仓为 C 档知识层**：无 understand 图谱（图谱列「—」），页面仅以 DeepWiki 为源——机制断言的行号锚均转写自 DeepWiki 页（seed/repo-pages-list.tsv 备注列）
- **企业功能不在 MIT 内**：ee/ 目录是 Source-Available——引用或二次开发 Den 部分须先核许可条款（deepwiki/1-overview.md L35）
- **三形态运维边界不同**：Desktop Direct 的本地文件直连 vs Self-Hosted 的可信远端 vs Den 多租户云——文件系统变更策略按形态而变（此句为本页引申），跨形态迁移先读 System Architecture（deepwiki/1-overview.md L107、L39）
- **知识层页数两口径**：REPOS.tsv 记 102 页，DeepWiki 目录实页数以 INDEX 为准

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 三形态与高层架构 | deepwiki/1-overview.md |
| monorepo 布局 | deepwiki/1.1-repository-structure.md |
| 运行机制与文件系统策略 | deepwiki/1.2-system-architecture.md |
| 桌面安装与首次会话 | deepwiki/2.1-desktop-installation.md＋deepwiki/2.3-your-first-session.md |
| 翻译系统 | deepwiki/10-internationalization.md |
| 故障排查三域 | deepwiki/11-troubleshooting.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；图谱列空记「—」）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`deepwiki/1-overview.md`；`deepwiki/10-internationalization.md`；`deepwiki/11-troubleshooting.md`；`deepwiki/INDEX.md`（目录清点）。本仓深资产目录仅 deepwiki/，无 onboarding/explain/README——按清单备注以 DeepWiki 概览页为源。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`；DeepWiki 页内锚转写为 L 行号）。转述声明：未重跑任何基准。
