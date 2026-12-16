# opencode（anomalyco fork）新人入门（ONBOARDING）

> 图谱基线：commit `1ec6bdc8c66`（dev，2026-08-07），3688 节点 / 8395 边 / 16 层 / 16 步 tour，fingerprints 1286 文件。行号锚均经 grep -n/cat -n 现场核实，数字口径为现场计数，与图谱摘要不一致处以现场为准（见第八节）。上游对照组：sst/opencode @031f82a（2026-05-29）全链产物见讲透Understand队列/opencode/。

## 一、一页总览

本仓是 **anomalyco 对 sst/opencode 的产品化 fork**（remote=github.com/anomalyco/opencode；README.md:56 `brew install anomalyco/tap/opencode`）。默认分支 dev，HEAD `1ec6bdc8c66`（2026-08-07）vs 上游图谱基线 031f82a（2026-05-29）——**两个代际快相差约十周，正是 V2 产品化的分化窗口**。版本同步抬升：主包 `1.18.15`（packages/opencode/package.json:3）vs 上游 1.15.12。

技术底座与上游同源但更彻底：

- **TS + Bun monorepo**：`packageManager: "bun@1.3.14"`（package.json:7），workspaces 覆盖 packages/*、console/*、stats/*、sdk/js、slack（package.json:24-31），运行时直跑 TS 源码。
- **Effect 生态深化**：上游用 Layer 做依赖注入，fork 进一步造出类型级 DAG 编排（LayerNode，见第四节）——Effect 从工具库升格为架构语言。
- **自研 llm 协议栈**：`@opencode-ai/llm` 依赖仅 5 项、零 @ai-sdk（package.json 实证），整体替代 Vercel AI SDK；ai-sdk 退居兼容后端（见第三节）。

**fork 差异实证（现场计数）**：上游 22 包 → 本仓 26 个带 package.json 的真包（另有 console/stats/sdk 三个 glob 目录与 docs/identity/containers 无清单目录）。上游没有的新包 **12 个**：cli/client/codemode/effect-drizzle-sqlite/effect-sqlite-node/httpapi-codegen/protocol/schema/script/sdk-next/server/session-ui（逐一比对上游清单得出），合计 335 个 ts/tsx 文件。既有包内另增生子系统（core 的 effect/ 与 control-plane、v1/ 双轨层），构成图谱 3688 节点主体。

**图谱收录口径**：.understandignore 仅排除图谱自身目录与二进制（共 4 行），实际分析 1286 文件、覆盖 13 个 workspace 包（opencode 2019 节点/core 765/llm 289/server 109/protocol 99/schema 88/sdk 67/http-recorder 61/plugin 48/其余 5 包合计 45，图谱按包统计实证）——UI/TUI/Desktop 外围包不在图谱内，读界面代码须直接进源码。

一句话定位：**把上游"单进程 coding agent"重构为"协议分层的多代际产品平台"——schema/protocol/server 独立成包、V1/V2 双轨并存、Effect 类型级装配，规模与纪律都上一个代际。**

## 二、架构分层（16 层层序）

图谱 16 层自底向上，依赖大势大体沿层号递增：

| 层 | 名称 | 文件数 | 职责与代表锚 |
|---|---|---|---|
| L01 | 工程配置与构建基设 | 73 | 根 manifest（package.json:7）、12 目标 Bun.build（script/build.ts）、Dockerfile、nix 三派生、install 460 行 |
| L02 | schema 领域事件内核 | 68 | index.ts:1-28 桶式转出 27 域；event.ts 事件工厂；event-manifest.ts:63 聚合 29 域定义 |
| L03 | llm 自研协议与供应商层 | 121 | 六种线协议+openai-compatible-chat 复用、12 家供应商、route 传输 HTTP+WebSocket |
| L04 | core 基础与 Effect 运行时 | 126 | **fork 核心增量**：LayerNode（effect/layer-node.ts 333 行）、app-node（fanIn=82 全仓第一）、FSUtil |
| L05 | core 持久化与数据迁移 | 76 | drizzle+SQLite：database.ts PRAGMA 调优、38 个迁移可重写树（migration/ 计数）、session/sql.ts 七表双代并存 |
| L06 | core 会话执行域 | 24 | V2 会话领域层：store 读取、runner/llm.ts（V1 单体重写）、run-coordinator 并发、context-epoch 代际 |
| L07 | core 插件宿主与供应商目录 | 45 | plugin/internal.ts 编排中心（fanIn=43 fanOut=34）、40+ 家 catalog transform、models-dev.ts 目录同步 |
| L08 | core 配置域服务与 v1 兼容 | 92 | event.ts 总线（638 行）、permission.ts（310 行）、**v1/ 双轨 shim 层** |
| L09 | opencode 会话引擎与提示词库 | 39 | session.ts CRUD（1018 行）、prompt.ts 引擎（1631 行）、processor.ts（718 行）、13 个提示词 txt |
| L10 | opencode 工具箱 | 43 | Tool.define 内核、registry（450 行）、edit.ts（737 行）、task.ts（360 行） |
| L11 | opencode 域服务与运行时支撑 | 128 | InstanceState、Config 两级合并（config/config.ts）、**run-service.ts 虚拟域桥**、runtime-flags |
| L12 | opencode CLI 与 TUI | 88 | index.ts yargs 23 子命令、run.ts 三模式（1011 行）、tui worker、effect-cmd |
| L13 | opencode HTTP 服务层 | 72 | httpapi/api.ts 总组装、errors.ts 21 个 TaggedError、workspace-routing（250 行） |
| L14 | protocol 与 SDK 双代协议栈 | 120 | protocol 17 路由组 61 端点、server handlers、sdk 双代（types.gen.ts 13622 行全仓最大） |
| L15 | 集成桥与插件生态 | 93 | ACP 13 方法（acp/service.ts 1105 行）、MCP、LSP、provider.ts（2011 行）、plugin SDK |
| L16 | 测试夹具与录制回放 | 100 | http-recorder 磁带状态机、七类密钥脱敏、httpapi-codegen、fixture |

与上游 15 层的关键差异：schema 独立成 L02（上游类型词汇表长在 core）、llm 提前到 L03（自研协议栈是底座而非适配层）、core 会话执行域（L06）与 opencode 会话引擎（L09）分离——同一能力切成"领域层+产品层"两截，是 V2 重构的直接疤痕。

## 三、核心链路：V2 会话引擎一个回合怎么走

**1. 入口分发**。`opencode` 命令进 packages/opencode/src/index.ts，yargs 装配 **23 个子命令**（grep 计数实证）。每命令经 effectCmd（cli/effect-cmd.ts）把 Effect 生成器适配成 yargs handler；run.ts（1011 行）支撑三模式：非交互单发/`--mini` 本地交互/`--attach` 远程交互。

**2. V2 会话引擎（core 与 opencode 两层协作）**。fork 重构主战场，与上游单巨石 SessionPrompt 不同，切成两截：

- **core 领域层**（packages/core/src/session/）：runner/llm.ts 是"V1 SessionPrompt 单体的重写"，文件头 43-91 行是带勾选框的设计清单（`[x]` 已实现/`[ ]` 待办），明言保持编排角色不重建巨石。每个 provider turn 装配系统上下文+历史翻译+工具物化，本地工具 FiberSet 并发结算后显式续跑，steer/queue 晋级、max-steps 收口。run-coordinator.ts 做键级并发协调（同 key 串行异 key 并发，settle 时 pendingWake 接力 successor fiber）；context-epoch.ts 管理上下文代际（压缩/revert 后的分界）。
- **opencode 产品层**（packages/opencode/src/session/）：session.ts 会话 CRUD（1018 行）；prompt.ts 引擎（1631 行）四入口 Input Schema（prompt.ts:1499/1527/1536）与 createUserMessage（模板+附件+图像+MCP 资源内联）；processor.ts 消费 LLM 流事件——Result 三态 "compact"/"stop"/"continue"（processor.ts:30），`@opencode/SessionProcessor` 服务（:79），DOOM_LOOP_THRESHOLD=3 熔断（:29，同名工具+JSON.stringify 相等输入连续三次）。

**3. LLM 路由：自研协议层取代 Vercel AI SDK**。session/llm.ts 定义 `@opencode/LLM` 服务（llm.ts:58），stream 入口（:357）分派**双后端**：原生 provider 走 LLMNativeRuntime.stream（llm.ts:227，日志键 llm.runtime: native），不可用回退 ai-sdk 适配器（:260）——**ai-sdk 从上游的唯一天降为兼容后备**。原生栈核心在 packages/llm/src/route/client.ts：Route = Protocol×Endpoint×Auth×Transport(或 Framing) 四轴不可变组合，compile 产出 prepared 传输流水线；六种线协议中 openai-compatible-chat.ts 整链复用 OpenAIChat.protocol 仅改 route id——接 OpenAI 兼容厂商不用 fork 协议。cache_control 断点在 anthropic-messages.ts:43-99 六处 Schema optional。

**4. 工具执行**。工具统一经 Tool.define（tool/tool.ts）定义；`@opencode/ToolRegistry`（registry.ts:256 ids 装配面）按模型/agent/权限过滤装配内建+插件工具。edit.ts（737 行）字符串替换编辑器带 levenshtein 歧义校正；task.ts（360 行）子代理派发支持 background 异步。输出过 Truncate 服务（MAX_LINES=2000/MAX_BYTES=50KB 双上限，超限落 truncation 目录）。

**5. run-service 虚拟域桥**。Effect 代码访问"当前实例/工作区"服务时经 packages/opencode/src/effect/run-service.ts 桥接：attachWith（:14-22）把 fiber context 捕获的 InstanceRef/WorkspaceRef 注入 effect，attach（:24-31）从 WorkspaceContext 与当前 fiber 自动收集——**虚拟域（fiber 引用）代替显式传参**，makeRuntime（:33-46）保证所有执行口强制过 attach；bridge.ts:5 与 app-runtime.ts:2 消费此桥。

## 四、fork 核心增量：六个上游没有的子系统

**1. LayerNode 类型级 DAG 编排**（packages/core/src/effect/layer-node.ts，333 行，fanIn=71）。类型级 DAG 节点（kind: layer/unbound/group+服务+依赖数组），walk/hoist/compile 实现遍历、提升与编译为 effect Layer，replacement 支持运行时替换，类型层用 Brand+条件类型静态校验缺失依赖。配套 app-node.ts（fanIn=82 全仓第一枢纽）定义 location/global 两级拓扑标签与两个工厂。**把 Effect Layer 从"运行时组合"升级为"可静态推理的装配图"，是 fork 最核心的架构语言**。

**2. location-services 位置级服务全集**（packages/core/src/location-services.ts:42）。`locationServices = LayerNode.group([...])` 汇聚 **36 个服务 node**（现场逐行计数：L43-L78 共 36 项，图谱摘要写 37 属约数偏差，见第八节勘误）——Location/Policy/Config/AgentV2/CommandV2/…/Snapshot/SessionRunnerLLM。buildLocationServiceMap（:84 起）为每个 Location.Ref 实例化整套服务，实现多位置工作区的服务隔离。关键注释钉版（L86-89）：replacement 必须在 hoist 期间应用——replacements 可引入新的带标签依赖，hoist walk 是唯一能把它们切回来的通道。

**3. control-plane 双目录**（core+opencode 各一份）。core/src/control-plane/ 是持久层（workspace.sql.ts：workspace 表，project_id 外键 cascade）；opencode/src/control-plane/ 是运行时（workspace-context.ts 等 7 文件，`@/` 别名实证指向 packages/opencode/tsconfig.json:12），提供 workspaceID 级虚拟域（run-service.ts:5 消费）。HTTP 面有独立 control-plane 路由组（httpapi/groups/control-plane.ts）与 RootHttpApi 分支。

**4. schema 事件内核 29 域**（packages/schema/）。独立 schema 包是 fork 的新契约层：index.ts:1-28 转出 27 域；event.ts 品牌化 evt_ 前缀事件工厂（define+durable 版本）；event-manifest.ts 聚合 **29 个域**的事件 Definitions 为单一 Manifest——事件总线权威注册表。core/src/event.ts（638 行）据此实现 PubSub+SQLite 双通道。

**5. protocol v2 61 端点**（packages/protocol/）。契约与实现分离：17 个路由组（groups/ 目录），`grep HttpApiEndpoint.(get|post|put|delete|patch)` 全包 = **61 个端点定义**（5 delete+33 get+1 patch+21 post+1 put，分方法统计）。session 组独占 17 端点（groups/session.ts），覆盖列表/创建/发消息（durable admit）/compact/wait/interrupt/revert 三步/history 分页/events（SSE）全生命周期。

**6. GLM-5.2 三拼写变体识别**（packages/opencode/src/provider/transform.ts:725）。`["glm-5.2", "glm-5-2", "glm-5p2"].some(...)`——为智谱 GLM-5.2 三种拼写统一识别 effort 变体；测试面覆盖 fireworks/zai-org/umans/openrouter/zai-coding-plan 五种 provider 前缀（test/provider/transform.test.ts:3736-3820）。**fork 直接为国产模型生态做的适配**，上游无此逻辑。

## 五、双轨与迁移：V1/V2 并存的五处活标本

V1→V2 换代中期，双轨痕迹遍布：

**1. V2 自命名空间重导出**。core 大量模块以 `export * as XxxV2 from "./xxx"` 转发（agent.ts:1 `AgentV2`、event.ts:1 `EventV2`、model.ts:41 `ModelV2`、project.ts:1-2 `ProjectV2`+`Project` 双名等；core 内 `export * as` 共 166 处、core+opencode 计 291 处，grep 现场计数）——同模块新旧两套名字并存，拆包后保持 import 兼容的脚手架。极致样本 core/src/session/message.ts 全文 2 行：自命名空间转发+schema 包 re-export，零自有逻辑。

**2. v1 config 迁移层**（packages/core/src/v1/config/，17 文件 1235 行）。每文件一个 `ConfigXxxV1` 自命名空间（agent.ts:1/mcp.ts:1/lsp.ts:1 等，现场计数 15 个）+ migrate.ts:1 迁移入口——旧配置格式的完整形状与迁移通道。v1/session.ts:1 `SessionV1` 同型。

**3. SDK v1/v2 双代客户端**（packages/sdk/js/）。src/ 的 v1 面与 v2/ 目录并存；v2/gen/types.gen.ts **13622 行全仓最大单文件**（wc -l 实证），是 V2 全部 API schema 生成投影；v2/client.ts 在 v1 基础上加 x-opencode-workspace 头与 /api/ 双 query 键。另有 sdk-next 包（6 文件）为下一代试验田。

**4. 迁移树可重写实证**（packages/core/src/database/）。migration/ 目录 **38 个迁移**（现场计数），migration.gen.ts 动态 import 全部模块；migration.ts 引擎三条路线：空库走 schema.gen 全量基线并标记全部已应用，已有 session 表走 applyOnly 增量，非空无 session 表则 die。applyOnly 兼容旧 Drizzle 日记（__drizzle_migrations 一次性播种到新日记表）——日记表可接管可重放，是可重写迁移树的直接证据。session/sql.ts 七张表里 message/part 是 V1 投影、session_message 是 V2 主存储（sql.ts:68/:82 vs :119），双代并存。

**5. auth 双轨：读 env 还是读 Flag**。server/auth.ts:17-19 用 Effect Config 声明 `OPENCODE_SERVER_PASSWORD`/`USERNAME`（动态，每监听器可重装 ConfigProvider），:37/:40 又回退 `Flag.OPENCODE_SERVER_PASSWORD`——Flag 是模块加载期冻结的 process.env 快照（flag/flag.ts:32）。两通道语义不同：Effect Config 跟随运行时重装，Flag 是启动快照；server.ts 每监听器新装 ConfigProvider 正是为堵这个缝。

## 六、数据与契约：workspace 互联与构建交付

**workspace 13 包映射**。图谱收录 13 个 workspace 包；互联面现场统计：被 `@opencode-ai/*` 引用的包名共 **26 种**（去重计数），消费最重的是 core（10 处依赖声明）/ui/sdk/schema（各 7）。**7 个包用 `./*` 通配 exports 直通 src**（core/opencode/protocol/schema/server 映射 `./src/*.ts`，ui/session-ui 映射 `./src/components/*.tsx`，逐包 json 读出）——这套桶导出使跨包 import 无需逐键声明，但对静态分析器是天然盲区（见第八节 scanner 勘误）。

**sdk js submodule**。packages/sdk/js 自身无 package.json（workspace 由根 glob 直收，package.json:27），v1+v2 双代结构挂在此路径下——找 SDK 清单要到 packages/sdk/ 一层。

**#sqlite/#pty/#fff 三条件导入**（packages/core/package.json:26/:31/:36）。bun/node 双运行时按条件切换原生实现：#sqlite 切 drizzle 驱动（配两个 effect-sqlite 新包）、#pty 切伪终端绑定、#fff 切远端取流实现。同型死配置见第八节 #db 勘误。

**Dockerfile CI 产物直搬**（packages/opencode/Dockerfile）。base 阶段 alpine+libgcc/libstdc+++ripgrep（:7，ripgrep 是内置 grep 工具的系统依赖）；build-amd64/arm64 两阶段分别 COPY 预编译 musl 二进制（:10/:13）——**镜像不在容器内编译，直接搬 CI 产物**，ARG TARGETARCH 条件选择（:15-16），RUN opencode --version 冒烟（:17）。

**nix 三级 callPackage**（flake.nix）。:37 node_modules.nix（依赖固定输出派生）→ :42 opencode.nix（CLI 主派生）→ :45 desktop.nix——三级派生链。node_modules.nix 以 fileset 圈定源跑 bun install --frozen-lockfile，产物 sha256 锁定。

## 七、新人路线（按 16 步 tour 分三档）

**第一档·骨架认知（1-2 天）：t01→t03→t09→t11**。从门面文档起步（README.md 安装/CONTEXT.md 领域语言/AGENTS.md 工程规范）；t02 看 monorepo 基设（根 package.json/turbo.json/sst.config.ts/nix 四平台）；t03 读 schema 包三件（index.ts:1-28 域词汇表/event.ts 事件工厂/event-manifest.ts 清单枢纽）——理解跨包契约的钥匙；t09 直捣会话引擎四件套（session/prompt/processor/llm）；t11 过工具箱（registry+edit/read/shell/task）。本档产出：能说清一个 prompt 从 CLI 到工具执行落库的路径。

**第二档·架构深潜（1 周）：t04→t05→t06→t08→t10→t12**。t04 是 fork 架构的钥匙——layer-node.ts/app-node.ts/location-services.ts 三件套读懂 global/location 两级作用域与 36 服务装配；t05 持久化（database.ts PRAGMA+38 迁移树+session/sql.ts 七表双代）；t06 core 会话执行域（重点读 runner/llm.ts:43-91 设计清单——"编排不重建巨石"的重写哲学）；t08 llm 自研协议（route/client.ts 四轴+两大协议精读）；t10 提示词库 14 个 txt；t12 权限链（permission ask/reply+server/auth.ts）。本档产出：能定位 bug 该去 core 还是 opencode 层修。

**第三档·按需专项（接触时再读）：t07→t13→t14→t15→t16**。t07 插件宿主（做 provider 适配时读）；t13 CLI 23 命令与 run 三模式；t14 server HttpApi（15 业务组+workspace-routing 四态中间件）；t15 protocol/SDK 双代（61 端点契约+types.gen 生成物）；t16 录制回放（recorded-test.ts 盒带+七类密钥脱敏）。

**读码前置**：Effect 的 Context.Service/Layer/Effect.gen 是硬前置，读本仓再加 LayerNode 的 group/hoist/compile 心智模型。建议先花半小时读 packages/core/src/effect/app-node.ts——fanIn=82 说明半个仓都踩它。

## 八、坑与勘误（源码级实证）

**fork 继承的死资产**（上游原样搬来）：

1. **copilot-gpt-5.txt 零引用**：prompt 目录 14 个 txt 之一（ls 计数），全 src grep 零命中，provider() 匹配走不到它。对比：新提示词 build-switch/meta/trinity 都有真实消费者（reminders.ts:12/system.ts:12/:15/:39），死资产是选择性的。
2. **plan-reminder-anthropic.txt 硬编码开发者路径**：第 10 行含 `/Users/aidencline/.claude/plans/happy-waddling-feigenbaum.md`——拷贝模板未清理的个人绝对路径。
3. **plan-enter.txt 零消费 + plan_enter 权限名残留**：`grep plan-enter` 全 src 零命中；但 `plan_enter` 权限键仍活在 agent.ts:127（deny）/:149（allow）与 run.ts:439——文件死了权限名没死，清理要连带。
4. **"dfdf 编辑器缓冲"不可检索**：任务口径提及此项，全仓 grep（排除颜色值 #fdfdfb/#dfdfe0 误中）零命中，tui/test/editor.test.ts 亦无此串——疑为笔记误植，按不可证伪处理，勿二次引用。

**死配置与硬编码**：

5. **#db 死 imports**：packages/opencode/package.json:25 的 `#db` 条件导入指向 storage/db.bun.ts 与 db.node.ts，但 storage/ 实际只有 schema.ts 与 storage.ts（ls 实证）——两个映射目标都不存在，`from "#db"` 全仓零消费。core 的 #sqlite/#pty/#fff（package.json:26/:31/:36）是活的同型机制，#db 是搬运遗留。
6. **thdxr 双路径**：script/trace-imports.ts:5 的 BASE_DIR 与 core/drizzle.config.ts:8 的 db url 均硬编码 /home/thdxr——非该开发者本机跑 drizzle 配置必炸。

**口径勘误（图谱摘要 vs 现场计数）**：

7. **location-services 37→36**：图谱与任务口径写 37，location-services.ts:43-78 逐行数得 36 项（34 个 `X.node` + ProjectCopy.refreshNode/ToolRegistry.toolsNode 两个非 .node 后缀条目）。
8. **scanner importMap 全空**：scan-result.json 的 importMap 对全部 1286 文件均为空数组（遍历实证，@opencode-ai 解析记录为 0）——图谱 4309 条 imports 边全部来自 worker 源码重扫；仅 opencode+core 两包源码就有 773 条 @opencode-ai import 语句（grep 计数），依赖图谱做影响面分析时要意识到这个底数。
9. **7 包通配 exports 是分析盲区**：core/opencode/protocol/schema/server 直通 `./src/*.ts`、ui/session-ui 直通 `./src/components/*.tsx`——桶导出无逐键声明，静态解析要靠规则推演。
10. **specs 双目录分裂**：根 specs/ 与 packages/opencode/specs/ 两处并存且内容不重叠，api.ts 已演化为 api.html 渲染产物。specs 并非全死——runner/llm.ts:58 仍引用 `specs/v2/session.md` 作 V1 parity 权威——引用前先确认落在哪个 specs 树。

**自举样本（本仓独有）**：script/beta.ts 是 beta 分支自动合流器（360 行）——拉取带 beta 标签的 PR 逐个 merge，**冲突时用 `opencode run -m opencode/gpt-5.3-codex` 让 opencode 自己解冲突**（beta.ts:6 定义 model，:171/:209 两处调用），typecheck/build 冒烟失败也交给 opencode 修，最终 force push——**产品用自己开发自己的活体自举管线**。

## 附：与上游（sst/opencode @031f82a）差异速查

版本 1.15.12→1.18.15（packages/opencode/package.json:3）；22 包→26 真包 +12 新包；LLM 栈从 @ai-sdk 为天反转为自研六协议+ai-sdk 回退后端（llm.ts:227/:260）；Effect 从运行时组合升为 LayerNode 类型级 DAG+两级作用域+36 服务位置装配；schema 独立成包聚合 29 域事件；迁移 20→38 个且日记表可重放；HTTP 面拆为 protocol（61 端点契约）+server+httpapi 三层；新增 GLM-5.2 三拼写适配（transform.ts:725）与 beta 分支自举合流器（script/beta.ts）。上游精读（TUI/会话引擎四件套/九级 Replacer 等同源资产）见讲透Understand队列/opencode/onboarding/，本文不重复展开。
