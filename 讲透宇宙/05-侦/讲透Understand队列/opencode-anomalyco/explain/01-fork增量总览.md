# 01 · fork 增量总览：十周分化窗的全景地图

> 仓：anomalyco/opencode @1ec6bdc8（dev，2026-08-07）；上游对照组 sst/opencode @031f82a（2026-05-29）。本篇是组 1 六篇的总纲，行号锚均经 grep -n/cat -n 现场核实。

## 一、角色定位：本篇在讲什么

本仓不是 sst/opencode 的镜像，而是一次**产品化改造的中间快照**。上游基线 commit 落在 2026-05-29，fork HEAD 落在 2026-08-07（`git log -1` 双仓核实），中间是约 **70 天/十周的分化窗**——上游"单进程 coding agent"在这十周里被重构为"协议分层的多代际产品平台"。版本号同步抬升：主包 `1.18.15`（packages/opencode/package.json:3）。

理解 fork 有两条正交的轴：**增量从哪来**（哪些代码是 fork 新写的、哪些是上游搬来的）与**身份往哪去**（分发渠道、仓库名、CI 门槛全部指向 anomalyco 自己）。本篇把这两条轴摊开，后续五篇（LayerNode/schema/llm/protocol/SDK）各自下钻一个核心增量子系统。

一句话定位：**这是一张"上游基因 + fork 突变"的全景对比图，读完应能回答"这个仓和 sst/opencode 是什么关系、差在哪、差了多少"。**

## 二、内部结构：增量清单与现场计数

**包级增量（现场 diff 计数）**。上游 packages/ 下 22 个子目录、15 个带 package.json 的真包；fork 32 个子目录、26 个真包。逐一 comm 对比 manifest 列表，fork 独有的 manifest 包共 **11 个**：

| 新包 | ts/tsx 文件数 | 职责 |
|---|---|---|
| session-ui | 96 | 会话 UI 组件 |
| tui | 204 | 终端界面（上游长在 packages/opencode/src/cli/cmd/tui，fork 抽包） |
| codemode | 33 | code mode 子系统 |
| server | 29 | HTTP 服务实现层 |
| cli | 21 | CLI 壳 |
| protocol | 24 | 61 端点契约（篇 5） |
| effect-drizzle-sqlite 上游已有 → 见勘误 | — | — |
| schema | 71 | 领域事件内核（篇 3） |
| httpapi-codegen | 13 | 生成管线辅助 |
| client | 16 | 客户端共享 |
| sdk-next | 6 | 下一代 SDK 试验田 |
| effect-sqlite-node | 2 | node 侧 SQLite 绑定 |

合计 11 新包 **515 个 ts/tsx 文件**（find 逐包计数）。**勘误一**：onboarding 旧口径"12 新包"把上游已有的 script（上游 packages/script/package.json 实存）与 effect-drizzle-sqlite 误计入、漏了 tui——现场 comm 计数 11 才是 manifest 口径真值。

**文件级增量**。packages/ 全量 ts/tsx：上游 2109 → fork 3248（find 计数，**+1139**）。任务书"+795 ts"口径在本地不可复现（各窄口径试过：src 内 +835、非 tsx +1017），本文一律用可复现的 find 全量口径。

**包内子系统增生**。既有包不是原样：core 长出 `src/effect/`（LayerNode，篇 2）、`src/control-plane/`、`src/v1/` 双轨层；opencode 长出 `src/server/routes/instance/httpapi/`。图谱 3688 节点的主体就在这些新子系统里。

**双轨五活标本**（V1→V2 换代中间态，后续篇各有下钻）：

1. **V2 自命名空间重导出**：core 内 `export * as` 共 166 处（grep -rc 逐文件累加，165 个文件）、core+opencode 合计 291 处——`AgentV2`（core/src/agent.ts:1）、`EventV2`（core/src/event.ts:1）等新旧双名并存。
2. **v1 config 迁移层**：core/src/v1/config/ 17 文件 1235 行，每文件一个 `export * as ConfigXxxV1` 自命名空间（agent.ts:1 `ConfigAgentV1`、mcp.ts:1 `ConfigMCPV1`……17 个全数核实）。
3. **SDK v1/v2 双代**：packages/sdk/js 下 src/（v1）与 src/v2/ 并存，v2/gen/types.gen.ts 13622 行全仓最大（篇 6）。
4. **迁移树可重写**：core/src/database/migration/ 38 个迁移（ls 计数）；session/sql.ts 七表并存——MessageTable（sql.ts:68）/PartTable（:82）是 V1 投影，SessionMessageTable（:119）是 V2 主存储。
5. **auth 双轨**：server/src/auth.ts:30-33 用 Effect Config 声明 `OPENCODE_SERVER_PASSWORD`/`USERNAME`（运行时可重装），:53/:56 又回退 `process.env` 直读——flag/flag.ts:32 是模块加载期冻结快照，两通道语义不同。

## 三、外部连接：身份锚点群

fork 的"独立身份"不靠声明，靠一整套可 grep 的分发锚点：

- **README.md 安装矩阵**：:54 `scoop install opencode`（Windows）、:55 choco、**:56 `brew install anomalyco/tap/opencode`**（fork 自有 tap，"recommended, always up to date"）、:57 `brew install opencode`（官方 formula，"updated less"——同一文档里两条 brew 路径共存）、:59 `paru -S opencode-bin`（AUR）、:61 nix `github:anomalyco/opencode`、:69 releases 指向 `github.com/anomalyco/opencode/releases`、:80 `brew install --cask opencode-desktop`、:82 scoop extras desktop。
- **install 脚本**（仓根单文件，460 行）：:184/:185/:194/:198/:201 五处 `github.com/anomalyco/opencode/releases` 下载 URL——curl 安装器直连 fork 自己的 Releases。
- **CI 门槛**：.github/workflows/deploy.yml:18 `if: github.repository == 'anomalyco/opencode'`（fork 身份守卫）；publish.yml:64 beta 分支发布到独立仓 `anomalyco/opencode-beta`（与篇 6 beta.ts 自举呼应）；stats.yml:12 同款守卫。
- **杂项**：package.json:122 repository url；github/action.yml:48 版本探测 curl 也指 anomalyco；CONTRIBUTING.md:30 连 models.dev 都指向 `github.com/anomalyco/models.dev` fork；SECURITY.md:41 安全公告通道。

这套锚点群说明 fork 已完成**分发闭环**：用户从 anomalyco 的渠道装到 anomalyco 的发布物，CI 只在 anomalyco 仓里跑真发布。

## 四、数据流：增量如何流进仓

fork 的代码流是三源汇合：

```
sst/opencode（上游 dev）
   │  定期 merge（上游 1.15.12 → fork 1.18.15 版本抬升）
   ▼
anomalyco/opencode dev 分支 ──► V2 重构提交（schema/protocol/llm/effect 新包）
   │                              │
   │                              ▼
   │                        beta 分支（script/beta.ts 自动合流，publish.yml:64 发 opencode-beta）
   ▼
production 分支（deploy.yml:18 守卫）
```

上游基因仍在流动：README 23 国语言文件、上游 prompt txt 库都是原样搬运——包括死资产（零引用的 copilot-gpt-5.txt、硬编码个人路径的 plan-reminder-anthropic.txt，见 onboarding 勘误）。fork 突变集中在新子系统里，两者在文件树上混居，**判断代码出身要看包归属与命名（V2 后缀/effect 目录/新包名），不能只看目录位置**。

一个微观标本：core/src/effect/ 下有个名为 `dfdf` 的文件（file 判型为 ASCII text），内容只有一行 `File to save in: ~/.local/share/opencode/worktree/.../effect/`——开发者把"待存路径备忘"直接存成了文件名，个人 worktree 绝对路径残留。onboarding 勘误曾按内容 grep 判"不可检索疑为误植"，实因它是**文件名**而非内容；这是 fork 卫生的活体证据，也提醒读码人：`export * as` 166 处的重导出森林里，藏着这类无扩展名杂物。

## 五、设计决策：为什么这样分化

1. **拆包优先于改包**。schema/protocol/server 从 core/opencode 里独立成包，本质是把"契约"与"实现"分离——schema 事件内核（篇 3）让 server/SDK/TUI 可以独立编译消费；protocol 61 端点（篇 5）让契约可生成 SDK（篇 6）。上游把这些类型长在 opencode 包内部，fork 则付出 11 个新包的仓库管理成本换解耦。
2. **双轨并存而非一步换代**。166 处 V2 重导出+17 个 V1 config 命名空间+七表并存，说明团队选择"新旧名字共存、逐步迁移"而不是断裂式重写。代价是认知负担（同一能力两个名字），收益是每个 PR 可以渐进切换。
3. **TUI 抽包是形态信号**。上游 TUI 埋在 CLI 命令里（src/cli/cmd/tui），fork 抽成 204 文件的独立包 @opencode-ai/tui——配合 session-ui 96 文件，说明 UI 层被当成可独立演化的产品面，而非 CLI 的附属。
4. **分发锚点全量接管**。五渠道同指 anomalyco、beta 走独立仓——fork 是长期产品线，CI 守卫（deploy.yml:18）防上游 fork 反向误触发。

## 六、新人提示

- **先读这篇的表，再进任何一篇专题**：11 新包清单就是 fork 的"开发区"，上游逻辑去 awesome-agents/repos/opencode 对照（本地有 @031f82a 完整 clone，可 diff）。
- **数字口径自防坑**：引用包数/文件数时注明口径——"26 真包（manifest）/32 目录"、"11 新增 manifest 包（非 12）"、"+1139 ts/tsx（find 全量）"。onboarding 的 37→36、29→28（篇 3）类偏差都出在口径混用。
- **判断代码出身的三板斧**：包名（新包必是 fork 手笔）、`V2` 后缀（fork 重构命名习惯）、`effect/` 目录（LayerNode 体系是 fork 独有架构语言）。
- **别信目录名信 manifest**：script/effect-drizzle-sqlite 上游就有，tui 才是新的；sdks/go、console/ 等目录无 package.json，是 glob 收编或纯资产。
- 下一篇路线：想懂"fork 怎么把 Effect 用成架构语言"读 02（LayerNode）；想懂"契约怎么分层"读 03（schema）；两条线在 05（protocol）汇合。
