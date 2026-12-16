# NVIDIA Personal AI Router（PAIR）Onboarding

> 图谱基线：4921 节点 / 7274 边 / 14 层 / 15 步 tour / validator 0 issues / fingerprints 1066 文件 @ 937cf6c9。
> 本文行号锚全部经源码核实（2026-11-12），与 `docs/architecture.mdx`（746 行）、`services/readme.md`、`desktop/docs/architecture.md`（392 行）三份权威文档交叉对账。

## 1. 一句话定位：把局域网里的推理引擎组织成"个人 AI 网络"

Personal AI Router（PAIR，产品名 `NVIDIA PAIR`，见 `desktop/src/shared/constants/app.ts:1-11` 的 `APP_DISPLAY_NAME`）回答一个非常具体的问题：**你桌上三台机器，一台跑 Ollama、一台跑 LM Studio、一台啥也没有，怎么让任何一个 AI 应用把整个局域网当成一台推理机用？**

它的答案分四层（`docs/architecture.mdx` "Cluster Shape" 节，L16-48 的 mermaid 图）：

- **Cluster**：一组互相配对的节点。没有 founder、没有 primary、成员对称，一个节点至多属于一个集群。
- **Node**：一台跑 PAIR 的机器，每台跑同一套服务，既可服务请求也可把请求路由出去。
- **Engine**：节点上的推理服务器——本仓只支持 Ollama 与 LM Studio 两个（`services/shared/engines/engines.go:129-141` 的 `all` 数组只有两项；前端侧 `desktop/src/shared/types/engines.ts:23` 是闭合字面量联合，注释明言"本仓没有自定义引擎概念"）。
- **Model**：属于某节点某引擎，不共享。同一模型在两节点是两份独立拷贝——**正是这种冗余让两节点对同一请求可互换**。

资格判定在层级最底部：请求点名模型，只有"运行中引擎持有该模型"的节点才有资格；集群成员资格只保证可达，不保证能力。这个"capability gate"贯穿整个 proxy 设计（见第 4 节）。

**命名纪律先钉死一条**：`.cursor/rules/engines-vs-backends-naming.mdc`（19 行）规定"引擎"指 Ollama/LM Studio 这两个推理引擎，"后端/组件"指仓内 Go 服务——文档与代码里 engine 一词专指前者，别把 `nvpair-engine-manager` 说成"引擎"，它是引擎的管家。引擎的生命周期由 `nvpair-engine-manager` 全权负责（本机发现/安装/启停/选端口，`docs/engine-lifecycle.mdx` 单独成篇），且**收养语义**贯穿始终：端口上已有引擎在跑就收养而非二启，被收养的实例 PAIR 无法停或挪——需要进程所有权的操作直接报错而不是假装成功（`services/nvpair-engine-manager/desiredstate.go` 把用户"开/关"期望持久化，跨关机经 RPC 恢复；`e2e_test.go` 466 行覆盖"准备关机取消启动中引擎"等端到端用例）。

支持平台与引擎矩阵见根 `README.md`（332 行）；`desktop/src/shared/utils/platform.ts` 把 `process.platform` 归一为 win32/darwin/linux 三值，非 win32/darwin 一律按 linux 处理。

## 2. 仓库地形：三大树 + 17 个 Go 模块

仓库由三棵树构成（外加 `fern/` API 定义与 `scripts/` 运维工具）：

1. **`services/`** —— Go 后端。**12 个 nvpair-* 二进制**（`services/readme.md` "This tree builds twelve Go binaries" + `services/build.sh:95-110` 的 `[idx/12]` 计数自证）+ `shared/`（共享库模块 `nvpair-shared`）+ `eap-noob/`（RFC 9140 库模块，无 main）+ `tests/`（跨服务集成测试，独立 go.mod）。
2. **`desktop/`** —— Electron 桌面应用。主进程/渲染层/preload/共享类型四层，外加 `desktop/native/` 的 macOS Swift PrivilegedHelper。
3. **`.agents/` + `.cursor/`** —— Agent 协作资产：68 张技能卡（`.agents/skills/`，其中 kaizen-ui 一套 62 个组件参考）与 27 条 `.cursor/rules/*.mdc` 工程规则。这个仓把 AI 结对编程当一等公民，改代码前代理必读（`.cursor/rules/system-architecture.mdc` 标 `alwaysApply: true`，247 行）。

**勘误钉版：常说的"17 个 Go 服务"实为 17 个 go.mod 模块**。全仓 `find -name go.mod` = 17 个：services/ 下 15 个（12 二进制 + shared + tests + eap-noob）加 `scripts/collectlogs/` 与 `scripts/inference-dispatcher/` 两个工具模块。其中 **12 个才是真正构建为可执行文件的服务二进制**；broker 监督的是其中 10 个 worker（`services/nvpair-ui-broker/README.md:18` "The broker supervises **ten** worker subprocesses"）。

所有 Go 模块名**均无域名前缀**（`module nvpair-proxy`、`module eapnoob`、`module tests`），跨模块依赖靠 `replace nvpair-shared => ../shared` 指向本地路径——这是标准工具链按 import 路径解析会大面积失败的根源（图谱阶段 783 条边靠人工补扫，见 README 勘误）。

通信约定全系统统一为**按行分隔的 JSON-RPC 2.0**：worker 与 broker 之间走 stdio（stdout 只留给协议帧，日志一律 stderr——往 stdout 打日志会腐蚀协议，这是硬规则），broker 与父进程默认 stdio、可用 `--ipc <path>` 换 Unix socket 或 Windows 命名管道（`services/shared/ipc/ipc.go:12` 的 `Dial`/`Listen` 平台分派；Unix 侧 `ipc_unix_test.go`、Windows 侧 `ipc_windows_test.go` 各自验证）。帧结构由 `services/shared/jsonrpc/jsonrpc.go`（200 行）的 `Message`/`Codec` 定义：请求/通知/响应三分、`Notify`/`Respond` 全家、最大帧限制。broker 永远只对一个对端说话——父进程拥有端点。

版本单一事实源是 `services/versions.json`：套件版本 `1.4.2` + 12 个组件各自 SemVer（proxy 1.3.0 / scanner 0.20.4 / tui 0.7.3 等）。`scripts/release-intent/lib.py`（451 行）负责"声明即自动 patch-bump"的发布意图解析。

## 3. 运行时拓扑：broker 是唯一父进程

进程模型一句话：**Electron 只 spawn `nvpair-ui-broker` 一个进程，broker 再 spawn 十个 worker**（`desktop/docs/architecture.md:23-45` 的进程表 + `services/nvpair-ui-broker/broker.go:149` 的 `Broker` 结构体）。

十个 worker（`services/nvpair-ui-broker/README.md:20-33` 表格）：

| Worker | 职责 | 客户端命名空间 |
| --- | --- | --- |
| nvpair-node-scanner | 发现守护：广播/浏览 `_nvpair-node._tcp` | `discovery:*` |
| nvpair-node-info | 本机 GPU/CPU/内存清单（HTTP :14318） | —（仅 HTTP） |
| nvpair-proxy | 单进程承载每引擎一个代理门面 | `ollama-proxy:*` / `lmstudio-proxy:*` |
| nvpair-engine-manager | 引擎/模型控制面 + 对等模型清单 | `engine:*` |
| nvpair-cluster-manager | 节点身份、PIN 配对、信任库 | `cluster:*` / `nodes:*` |
| nvpair-workload-manager | 集群负载中继 | `workloads:*` |
| nvpair-job-scheduler | 按 pending+GPU 压力给节点排序 | 内部 |
| nvpair-errors | 错误登记库 + 跨节点同步 | `errors:*` |
| nvpair-node-settings | 每节点偏好 KV 存储 | `settings/*` |
| nvpair-manual-nodes | 手工登记节点（10s 探测） | `node/*` |

**只有 scanner 是必需的**；其余 worker 缺二进制时 broker 照常运行、只是没有那项能力（`broker.go:1982` 的 `startOptionalWorker` 把"可选 spawn"封装成一个通用函数）。scanner 首次 spawn 失败是致命的——没有发现就没有一切（`broker.go:606` `spawnScanner`）。`nvpair-errors` 是特例：它死了没法把死讯报进自己，崩溃日志走 stderr（README "Supervision & recovery" 节）。

监督策略（README 同节 + `docs/architecture.mdx:105-115`）：进程意外退出按指数退避重启（约 1s→16s），每个不健康窗口预算 5 次，存活 60s 视为恢复、预算重置；崩溃产生粘性错误条目 `supervisor:subprocess-crashed:<name>`，恢复清除，预算耗尽则条目留存、worker 保持下线。**一个 proxy 进程一个 supervisor，不是每引擎一个**：proxy 崩溃条目按进程名记，重启把所有门面一起拉回来，但终态失败会逐引擎释放端口所有权门（`broker.go:861` `spawnProxy` / `broker_lifecycle_test.go` 验证此语义）。

`broker.go`（3600 行，全仓最大 Go 文件，120 函数/12 类）的主循环骨架：`Serve`（`broker.go:2042`）拉起全部 worker → `readLoop`（`broker.go:2588`）读父进程 JSON-RPC 帧 → `handleMessage`（`broker.go:3105`，约 300 行的分发巨函数）按方法名路由到各 worker 的转发器（`forwardEngineNotification:1466`、`forwardProxyNotification:2375`、`forwardClusterManagerNotification:2707`、`routeProxyWorkload:2507` 等）。

broker 亲自做三件不外包的事（README L35-56）：
- **引擎广播**：每 5s 轮询本地 Ollama/LM Studio，把运行中引擎端口（`ol`/`lm`）注册进本机唯一的 `_nvpair-node` 记录；
- **负载经纪**：给 proxy 发的 `workload:*` 事件盖上本节点 ID（`stampNodeID:2538`），应用到权威 store，喂给 scheduler，再转发 workload-manager 广播；陈旧清扫由 `runStaleWorkloadSweep:3000` 负责；
- **调度遥测**：按 `hostUuid` 键控的源感知缓存（scanner 优先），scheduler 重启后回放（`cachePrioritySnapshot:1807` / `repushPriority:1934`）。worker 重启还有一层"末段重放"：workload-manager 拉起后 `rehydrateWorkloadManager`（`broker.go:1068`）把最近 60s 的终态帧回放给它（`workloadTerminalReplayWindowMs = 60_000`，`broker.go:1018`），scheduler 同理吃 `replayActiveWorkloadsToScheduler`（`broker.go:1198`）——监督重启不是冷启动，视图尽量无缝接续。

失败语义按方向不对称（`docs/architecture.mdx:100-116`）：引擎有就绪探测+周期健康探测，失败升服务错误；worker 只有进程活性，**挂起不被检测**——代码自己承认这个缺口（"a worker that is running but wedged. Nothing detects that today"），症状是请求超时或 UI 静默停更，恢复手段是 Settings > Service 手动重启。

## 4. 控制面与数据面：两条分离的通路

**控制面（命令下、事件上）**：渲染层 → `window.pairApi` → preload → Electron IPC → broker JSON-RPC → worker。全部本地，broker 对 worker 的 stdio 中继**不是集群传输**——远端节点的事实经由各 peer 服务到达，再以通知形式浮出（`docs/architecture.mdx` "Control Flow" 节）。逻辑通道契约在 `desktop/src/shared/types/ws-channels.ts`（`WsInvokeChannelMap`/`WsPushChannelMap`），Electron 原生操作走 `desktop/src/shared/types/ipc-channels.ts`（158 行，只管窗口/托盘/剪贴板/服务生命周期）。

**数据面（推理 HTTP）**：不经过渲染层-broker 的 JSON-RPC 通路。外部应用 → 本地 proxy（明文 HTTP，仅回环）→ 本地引擎，或 → 对端节点 proxy（mTLS）→ 对端引擎。一请求一节点，proxy 从不拆分（`docs/architecture.mdx` "Inference Data Flow"）。

proxy 的路由决策产出**有序 failover 列表**而非单一赢家（`services/nvpair-proxy/proxy.go:1940` `resolveCandidates`）：手动 pin 的节点（仅 TUI 可设，桌面永远不 pin）> scheduler 优先序 > 按稳定节点 ID 兜底。pin 不能压过模型资格——被 pin 节点不持有该模型时自动排序继续。

`handleHTTP`（`proxy.go:1149`，至 `resolveCandidates` 前的 L1939，约 790 行的单一函数）是全系统最重的一块：请求 ID 预分配 → `bufferBodyAndModel`（`proxy.go:222`）缓冲请求体并解析模型 → `resolveCandidates` 按模型资格过滤 → 推理请求 `reserveCandidate`（`proxy.go:2103`）在转发前本地占座（防止并发突发全涌向同一空闲节点——调度器反馈滞后窗口的本地方补丁，defer 保证恰好释放一次）→ `serveModelList`（`proxy.go:936`）对 `/v1/models`、`/api/tags` 并发扇出合并（模型清单从"路由"豁免）→ 无候选时返回可操作的本地 `502`，绝不扩大候选集。失败切换的窄语义：仅 `404` 视为可重试（owner 清单过期），`400/422` 这类客户端错误重试必同败，不重试（`docs/architecture.mdx` "Failover and Inventory Freshness"）。

**端口反转是产品灵魂**（`docs/architecture.mdx:473-501`）：proxy 占据引擎的惯用端口（Ollama 11434 / LM Studio 1234），引擎本尊退到 11435+/1235+ 回环——存量客户端零改造获得整个集群。standalone 模式 Ollama proxy 默认 11435；broker 下端口空闲才用 11434（`services/readme.md:24-26`）。继承的 `OLLAMA_HOST` 指向其它本地明文端口时，broker 给 proxy 一个规范化回环别名并纳入两个 proxy 与所有引擎的端口预留计划（`broker.go:682` `ollamaFacadeSpec` / `services/nvpair-proxy/facade.go:648,667`）——搬迁中的引擎永远砸不到别名上。撞端口时 PAIR 一律让位而非硬抢：未知进程绝不动、收养的引擎不杀、proxy 让到空闲端口并告警（`broker.go:842` `ollamaFallbackPort` + `proxyportbump_test.go` 580 行全矩阵验证）。

**scheduler 是策略组件不是数据面**（`services/nvpair-job-scheduler/spec.md` §1 明示）：不碰推理流量、不直接连 proxy、不持有 socket。排序经三步中转：broker 喂 workload 事件+紧凑 GPU 遥测 → `schedule.go:83` `rankAt` 排序 → broker 把序推给 proxy。排名 = pending 数（Ollama+LM Studio 合并计数）+ GPU 压力（0-3 档，40%/70%/85% 阈值，下行阈值更低防抖动；缺失/超 10s 遥测取中性值 1），变化才发布、1s 定时对账（`schedule.go:65` `recomputeAll` / `schedule.go:135` `emitIfChanged`）。`docs/architecture.mdx` "Scheduler Limitations" 节以罕见坦诚列出八条局限（看不见容量、多 GPU 取最忙设备、每 workload 等权、不考虑模型加载态、只统计 PAIR 路由的流量、双引擎一池、视图最终一致、未排序节点退化为 ID 序）——读它比读营销文案有用得多。

proxy 侧的请求生命周期全程可观测：`proxy.go:106` `RequestStartedEvent` / `:135` `RequestEvent` 两类通知把每次转发（含拒绝路径——拒绝不发 Started 但完成事件仍撞失败计数器，`handleHTTP` 开头 L1153-1159 的注释把这一不对称讲透）上报给 broker，盖上节点 ID 后进负载视图；活动度上报每 2s 一拍（`proxy.go:455` `activityReportInterval` / `:465` `reportActivity`），正是 scanner 驱逐检查"近 1 分钟推理活动"的数据来源。请求内的失败切换由 `attemptClaim`（`proxy.go:639`）管理尝试权——commit/abandon 二态防双计；`awaitFirstBody`（`:699`）给上游首字节设预算，超时算 `errFirstBodyTimeout` 可换下一家；`errTargetGone`（`:616`）覆盖目标节点在请求中途掉出发现的场景。重试预算 `maxDispatchAttempts=5`（`:535`）、作业截止 `jobDeadline=10min`（`:539`）、退避序列 1/2/4/8s（`:553`）。

## 5. 安全模型：PIN 配对、mTLS 与"一个端口两种人格"

节点间流量大体走 **mutual TLS**：每节点持稳定 UUID + 自签名叶证书，配对把双方证书互相 PIN 到对方 UUID 上；集群门禁端点校验调用者证书是否 PIN 给现任成员（`services/shared/clustertrust/clustertrust.go:75` `Trust` 类、`:174` `MatchDER`、`:222` `VerifyClientPin`、`:239` `ClientTLSConfig`）。证书与 PIN 归 cluster-manager 管（33 个源文件里 `truststore.go`/`admission_store.go`/`pairing.go` 等）。

**例外面是刻意的**（`docs/architecture.mdx:148-166` 的表格）：配对本身明文（信任尚不存在，六位 PIN 就是认证）；**节点遥测明文且不鉴权**——被定位为最低敏感面，实际后果是同子网任何设备都能读主机名/硬件/利用率，文档直说"不可接受的网络别跑 PAIR"。

**一个端口两种人格**（`services/nvpair-proxy/facade.go:466` 注释块 + `docs/architecture.mdx:168-190`）：TLS 握手记录首字节必为 `0x16`，任何 HTTP 方法都不是——监听器按首字节分流：非 `0x16` 走明文 HTTP（仅回环，非回环来源 403，`facade.go:598` 的 loopback 校验）、`0x16` 走 mTLS。本地应用免证书，节点间推理永不明文。两个推论：**非节点机器无路可进**（明文要回环、mTLS 要 PIN 证书）；**对端请求被服务而非被转发**（mTLS 入口直进本节点引擎，不再进候选选择——请求不允许链式穿越第三节点）。

信任引导的密码学底座是 `services/eap-noob/`：RFC 9140 EAP-NOOB 的**传输无关** Go 实现——只消费/产出协议消息字节，中继与带外传递由调用方负责（`eapnoob.go:145` 行总纲；`association.go:11` `Association`（PeerId/NAI/密码套件/共享密钥 Kz）+ `:27` 线程安全 `MemoryStore`；`crypto.go:28` 密码套件、`:52` 支持套件 `[2,1]`（ECDHE P-256 与 Curve25591 按套件号降序偏好）、`:60` 密钥对生成、`:115` ECDHE 共享秘密 Z、`:135` HMAC-SHA256）。协议状态机 `State`（`eapnoob.go:25`）走 OOB 配对五态，错误码对齐 RFC 9140 §5.3 Table 10 的 1001-2004（`errors.go:46` 行）。`example_test.go`（80 行）是 Server/Peer 完整对话的可执行文档。

cluster-manager 自己是台"状态机存储动物园"：成员准入（`admission_store.go`）、信任材料（`truststore.go`）、墓碑（`tombstone_store.go`）、拆除（`teardown_store.go`）、迁移证明（`removal_proof.go`）五类存储各管一段生命周期，配对流程（`pairing.go`）、邀请与过期（`invite.go`/`invite_expiry.go`/`invite_provenance.go`）、退群（`leave.go`——成员不可达不阻塞退群）、成员资格收养（`identity_adopt_test.go`：首次铸造收养既有节点 UUID，集群管理器先起时自铸）。原子写工具 `fsutil.go` 四路径（创建/替换/瞬态重试/非瞬态快速失败）被全服务复用。对端地址故障转移（`peer_addr_test.go` 418 行）：预算覆盖整个候选遍历、记录地址优先、mDNS 刷新保留仍在广播的地址——多宿主主机现实里"试下一个地址"是常态而非异常。

CORS 语义要精确：**proxy 不加任何宽松 CORS 默认**——透传上游引擎的 CORS 决定与拒绝，网页要过 PAIR 用模型必须引擎本身允许该来源，集群级请求需要所有应答引擎都允许（`docs/architecture.mdx` Trust Boundaries §3）；预检请求对候选并发探测（`proxy.go:1174-1185`）。

## 6. desktop 四层解剖：Electron 主进程是"状态树 + 监督者"

渲染层从不直连后端进程。四层各自的关键文件：

1. **渲染层**（`desktop/src/ui/`，78 个 tsx + 17 个 store 文件）：React + zustand。store 按领域切分（`connection.store.ts` 镜像桥接状态、`engine-status.store.ts`、`discovered-nodes.store.ts`、`pending-actions.store.ts` 362 行——后端对引擎/模型命令几乎无即时反馈，点击即翻转禁用态防重复提交的乐观 UI）。组件群覆盖 AppBar/ClusterSettings/ModelHub/ModelManager/NodeList/Workloads/InvitePairingPanel 等主视图与一批通用件（`DialogHeader.tsx` 39 行、`GpuRadialChartSvg.tsx`、`SvgLineChartSvg.tsx` 自绘图表）；图标走 Lucide 再导出（`icons.tsx` 88 行）。全 UI 用 kaizen-ui 设计令牌（design tokens）配色而非裸 Tailwind 色值，自动获得亮暗主题（kaizen-ui 技能卡 SKILL.md 的 General Guidelines：组件优先于 div、**禁止 emoji**）。
2. **preload 桥**（`desktop/src/preload/`，33 行入口 + api/ 目录）：`window.pairApi`（服务数据）与 `window.windowApi`（Electron 原生）两个 allowlist 面，经 `service-bridge:invoke`/`service-bridge:push` 信封过 IPC。
3. **Electron 主进程**（`desktop/src/electron/`，249 行 `main.ts` 入口）：核心是 `service-bridge/` 目录——
   - `modular-state.ts`（2634 行，桌面端最大文件；`:887` `class ModularBridgeState`，`:2629` 单例 getter）：聚合引擎状态/模型列表/节点/遥测/日志/错误的可订阅状态树，55 个解析函数把各子进程 JSON 归一为强类型快照；
   - `modular-supervisor.ts`（2247 行；`:864` `onBrokerReady`、`:1680` `pullModel`、`:1791` `pullModelRemote`、`:2242` 单例 getter）：NVPAIR 子进程舰队生命周期——二进制定位走 `cli-bin` manifest（`:98` `readCliBinManifest`，构建时 `desktop/scripts/build-modular-binaries.ts` 记录源身份/版本/哈希，**拒绝 manifest 外的意外文件**，手工塞的二进制会被抓）、启动/重启/退避、优雅关停（`:73` `prepareLocalEnginesForShutdown`）、模型拉取/删除参数编排（本地与远程两套）；
   - `json-rpc-subprocess.ts`（365 行）：spawn + readline 分帧 + 请求-响应 id 配对 + 通知事件，含敏感信息脱敏日志；
   - `empty-handlers.ts`（729 行，25 个处理函数）：UI invoke 通道的分发层（集群身份/成员/引擎开关路由等）；
   - `node-info-poller.ts`（462 行）：**Electron 唯一自发的服务数据 HTTP 调用**——每 2s 轮询各发现节点的 `/v1/node-info`（比 broker 控制面暴露的更富），连续失败退避 4/8/16/30s；
   - `connector/index.ts`（201 行；`:134` `initializeConnector`、`:170` `restartConnector`、`:179` `destroyConnector`）：broker 子进程连接的初始化/销毁/重启，串行化 destroy+init 防并发重启竞态。
   - `ipc/safe-handle.ts`：类型安全 IPC 处理器工厂——通道与 handler 签名按 `IpcChannelMap` 校验，是无类型 `ipcMain.handle` 与强类型 IPC 系统间唯一信任边界。
4. **共享类型层**（`desktop/src/shared/`）：主/渲染双进程契约（`engines.ts`/`ipc-channels.ts`/`ws-channels.ts`/`engine-api.ts`——命令 fire-and-forget、错误经 `errors:update` 推送、状态全走推送不走命令响应）。

macOS 特有：`desktop/native/PrivilegedHelper/main.swift` 经 `socketfilterfw` 施加应用防火墙规则——`networkedBinaries` 列 7 个有监听的二进制（`main.swift:38`；`main.swift:53` `legacyNetworkedBinaries` 只回收旧版授权的 `ollama-proxy`/`lmstudio-proxy` 名，升级不留尸），stdio-only 的 broker/node-settings/manual-nodes/job-scheduler 不给规则。该清单与 `desktop/src/shared/constants/modular-binaries.ts:42` 的 `needsFirewallAccess` 布尔由 `npm run service-contracts:check`（`desktop/package.json:34`）交叉验证——**一处改动两处同步，机器可查**。

## 7. 终端形态与观测群：headless 等价能力

**nvpair-tui**（`services/nvpair-tui/`）是纯 Go 终端客户端：`main.go:32` 解析 flag、`supervisor.go:80` `Spawn` 拉起**自己的** broker 并监督（所以 TUI 与桌面应用不能同机同跑——两棵进程树争同一批端口/引擎/持久设置，`desktop/docs/architecture.md` "Terminal use" 节明令禁止）。`rpc/codec.go` 的 Message/RPCError 形状刻意与 `nvpair-ui-broker/jsonrpc.go` 镜像防漂移；`rpc/client.go` 的通知缓冲队列吸收突发，`rpc/client_test.go` 用 `net.Pipe` 内存全双工连接验证请求-响应配对与断连关闭。21 个 view 文件（`ui/ui.go:43` `defaultViews` 组装）覆盖节点/引擎/负载/集群/日志/设置；**全系统唯一的节点 pin 入口在 TUI 的 Proxies 视图**（`ui/proxies.go:92` enter 选节点、`:94` 按 a 回自动——桌面应用从不 pin，只渲染路由状态让调度器决定）。打包后的 `nvpair` PATH 命令就是它：Windows 在 `<userData>\bin` 生成 `.cmd` 并追加用户 PATH，类 Unix 写 `~/.local/bin` 或 `/usr/local/bin`，Debian 包装到 `/usr/bin/nvpair`（`desktop/src/electron/nvpair-command.ts`）。TUI 的回归测试也有可借鉴处：`ui/engines_test.go` 钉死 pullParams 必须同时带 name（Ollama `/api/pull` 的键）与 model（LM Studio `lms get` 的占位符）——曾经只发 name 导致 `lms get ""` 静默失败。

**节点观测四件套**织出集群实时画像：
- `nvpair-node-scanner`：发现守护（`scanner.go:64` `Scanner`、`registry.go:24` 本机记录注册表、`directory.go` 远端目录）。每 5s 扫描、容忍 3 连失；驱逐前四道活性检查（近 1min 推理活动/新遥测/直探 node-info/探 engine-manager 端口），**刻意避开 proxy 端口**（那是服务路径，不该被当活性探针）。记录替换也要先确认身份——未鉴权公告里的同地址同主机名只把旧记录标记为嫌疑，不能直接顶掉。
- `nvpair-node-info`：:14318 明文 HTTP 服务，`/v1/node-info` 出 GPU/CPU/内存清单，darwin 有特化采集。
- `nvpair-manual-nodes`：mDNS 被过滤的网络靠手工地址进线，10s 定频探测，先按输入地址键控、对端报出 UUID 后重键控。
- `nvpair-node-settings`：typed KV 存每节点偏好。

**负载与错误两中继**：`nvpair-workload-manager`（`manager.go:78`；`:389` `broadcastFrame`、`:413` `broadcastLoop`、`:496` `resyncLoop`——活跃快照 + 周期 resync 的最终一致广播）与 `nvpair-errors`（manager/peersync 把错误登记库跨节点同步）。

**发现线格式**由 `services/shared/noderec/noderec.go` 契约化：单条 `_nvpair-node._tcp` TXT 记录携带 `v=1;uuid=...;cluster-uuid=...;ip=...;ni=14318;ol=11434;lm=1234;er=14319;wl=14320;cl=14321;em=14322`（`:13` 注释的线格式样例；`:88` 起的紧凑键 `ServiceOllama="ol"` 等）；每串受 RFC 6763 §6.1 的 255 字节限（`:81` `maxTXTStringLen`）；**模型清单绝不在 TXT**——太大，走 engine-manager 的 HTTP 面。固定端口表（14318-14323）让 broker 免握手告知 worker 该听哪。

mDNS 应答器是自研的（Windows 根本不带系统级 mDNS）：接收 socket 与短命的按接口发送 socket 都绑 UDP 5353（RFC 6762 要求），设 `SO_REUSEADDR` 与 Bonjour/Avahi 及兄弟 PAIR 进程共存；Darwin 发送侧额外设 `SO_REUSEPORT` 模拟 BSD 组播共享，**Linux 刻意不设**——那里 REUSEPORT 会把单播应答负载均衡进短命发送 socket、把应答从长命接收者手里偷走（`docs/architecture.mdx:596-607`，平台差异写得极清楚）。节点 UUID 从不取主机名（mDNS 实例名默认主机名，两台同名机会静默合并成一个节点）——一切以持久化 UUID 键控，集群管理器铸过就复用，没跑过由 scanner 铸一个。

**跨服务集成测试**在 `services/tests/`（独立 go.mod）：broker 监督语义（崩溃重启/可选 worker 缺席降级）、集群数据面（配对/中继/负载传播）、proxy 端口撞移矩阵都在这里做真进程级验证——单模块测试替代不了多进程时序，这层是质量底线。

## 8. 新人上手路径与避坑清单

**读文档的顺序**（权威性从高到低）：`docs/architecture.mdx`（代码不一致时它说了算——但它自己也声明"当文档与代码冲突时"以 `services/nvpair-ui-broker/README.md` 等 Authoritative Files 为准，见其 "Authoritative Files" 节）→ `services/readme.md` → `services/nvpair-ui-broker/README.md`（580 行，broker API 与 worker 所有权权威）→ `desktop/docs/architecture.md` + `frontend-api.md` → 各服务目录 README + `spec.md`（scheduler 的 spec 写得尤其好）。

**构建**：`services/build.sh`（Linux/macOS）或 `build.bat`（Windows），需 Go 1.25+ 与 jq；产物 12 个二进制落 `services/build/bin/`。desktop 树用 `desktop/scripts/build-modular-binaries.ts` 按 `modular-binaries.ts` 清单编译到 `cli-bin/`。**别手工单编一个组件不重新 staging**——broker 会继续跑 `build/bin/` 里旧的。

**测试纪律**：每模块测试与源码同目录；跨服务用例在 `services/tests/`（独立 go.mod）；desktop 有 `typecheck:node/web/test` 三段（`desktop/package.json:24`）。改 Swift 防火墙清单或 modular-binaries 时先跑 `service-contracts:check`。

**六个最容易踩的坑**：
1. 把 broker-worker stdio 当集群传输——它只到本机；节点间是各 peer HTTP 服务直连，无中心 broker。
2. 以为有 `/health` 端点或 broker 心跳 worker——都没有；worker 只有进程活性（挂起不检测），引擎才有健康探测。卡死的 worker 只能 Settings > Service 重启。
3. 忘了端口反转语义：Ollama 桌面应用先起、占了 11434，PAIR 让位后请求直达本机 Ollama，完全不走路由——"请求通但 Jobs 视图空"的经典故障（`docs/troubleshooting.mdx`）。
4. 在模型名上找"负载均衡"幻觉：单拷贝模型没有均衡可言，请求全去持有它的节点；复制模型到多节点才给 scheduler 发挥空间。
5. 改 Go 模块 import 时不认域名前缀——`nvpair-shared/...` 是本地 replace 的模块名，不是可拉取的远程路径。
6. 收养（adopted）的引擎不可全管：PAIR 没启动的进程不能停/不能挪端口，相关操作返回错误而非硬来——这是有意的设计诚实。同理，对已被占用的惯用端口 PAIR 选择让位并告警，绝不与未知进程争抢——排查"为何路由没生效"先看端口被谁占了。
7. 两个"settings"不是一个东西：`nvpair-node-settings` 是每节点偏好 KV 库（启动项/显示名之类），引擎的启动端口与开关配置在 broker 的 `enginesettings.go`（742 行）与 engine-manager 的 desiredstate 两处协同——改设置先认清自己动的是哪一层。

**给 AI 代理的入口**：`.cursor/rules/agent-onboarding.mdc` 与 `services-agent-onboarding.mdc` 是机器可读的入门；改 UI 前查 kaizen-ui 技能卡（62 组件参考 + DESIGN_TOKENS/ICONS/CONFIGURATION 三指南）；提交前 `enforce-commit-signoff.js` 钩子强制 DCO 签名。规则层还有三条高频引用：`imports-discipline.mdc`（导入纪律）、`state-and-auto-start.mdc`（状态与开机自启的边界——哪些状态属 node-settings、哪些属 enginesettings）、`services-change-propagation.mdc`（改一个服务契约时要向哪些消费方传播）。desktop 侧杂项但有用的：托盘常驻（`desktop/src/electron/tray.ts`）、自动更新器（`updater/`）、模型中心（`model-hub/`）、推理演示定时器（`inference-demo-schedule.ts`，其分发器 `scripts/inference-dispatcher/main.go` 60 行是**唯一被 Electron 直接拉起的非 broker 可执行文件**，`.cursor/rules/system-architecture.mdc` 特别标注）。日志收集脱敏器 `scripts/collectlogs/main.go`（330 行三模式，配套 868 行测试——仓内最大 Go 测试）在用户报障时做 UUID 保留/MAC 指纹脱敏的管线级验证。

---

### 附：本仓"值得带走的三个设计"

1. **端口反转 + 两班倒监听**（`0x16` 分流）：存量客户端零改造接入、集群面强制 mTLS、非节点机器结构性无路可进——一个首字节判断同时解决兼容与安全。
2. **调度器三段解耦**：scheduler 无 socket 只发有序列表、broker 做唯一中继、proxy 加本地占座补反馈滞后——"policy/relay/reservation"三层各管一段，局限也诚实成文。
3. **契约的机器化**：`versions.json` 单源、`service-contracts:check` 校验 Swift/TS 双清单一致、TUI codec 镜像防漂移、engines.go 把引擎名做成四处一致的编译期约束——把"两处必须同步"从纪律变成检查。
