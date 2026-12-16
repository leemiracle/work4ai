# 03 · desktop：Electron 四层与 service-bridge 心脏

## 角色定位

`desktop/` 是 PAIR 的图形形态：Electron 应用包着一棵 Go 服务树。铁律一条——**渲染层从不直连后端进程**（`desktop/docs/architecture.md:10-13`），Electron 主进程独占进程生命周期，向 UI 暴露类型化 preload 桥。四层：渲染层（React+zustand）→ preload 桥 → Electron 主进程（service-bridge 心脏）→ 共享类型契约层。

## 内部结构

主进程核心全在 `desktop/src/electron/service-bridge/`：

- `modular-state.ts`（2634 行，桌面端最大文件；`:887` `class ModularBridgeState`、`:2629` 单例 `getModularBridgeState`）：可订阅状态树，聚合引擎状态/模型列表/节点/遥测/日志/错误，55 个解析函数把各子进程 JSON 归一为强类型快照（`desktop/src/electron/service-bridge/modular-state.ts:330`（parseServiceErrors）、`desktop/src/electron/service-bridge/modular-state.ts:393`（parseWorkloadsInitial） 等）。
- `modular-supervisor.ts`（2247 行；`:2242` 单例 getter）：子进程舰队监督——`desktop/src/electron/service-bridge/modular-supervisor.ts:98`（readCliBinManifest） 读 cli-bin 清单（构建时记录源身份/版本/哈希，拒绝清单外文件）、`desktop/src/electron/service-bridge/modular-supervisor.ts:864`（onBrokerReady） 订阅中继、模型编排 `desktop/src/electron/service-bridge/modular-supervisor.ts:1680`（pullModel）/`desktop/src/electron/service-bridge/modular-supervisor.ts:1742`（deleteModel） 与远程三件 `desktop/src/electron/service-bridge/modular-supervisor.ts:1791`（pullModelRemote）/`desktop/src/electron/service-bridge/modular-supervisor.ts:1839`（installEngineRemote）/`desktop/src/electron/service-bridge/modular-supervisor.ts:1882`（toggleEngineRemote）、优雅关停 `desktop/src/electron/service-bridge/modular-supervisor.ts:73`（prepareLocalEnginesForShutdown）、启动超时 `desktop/src/electron/service-bridge/modular-supervisor.ts:57`（ModularStartupTimeoutError）。
- `json-rpc-subprocess.ts`（365 行）：spawn + readline 分帧 + id 配对 + 通知事件，含脱敏日志。
- `empty-handlers.ts`（729 行）：25 个 UI invoke 处理函数（集群身份/成员/引擎开关路由本地远程/初始快照）。
- `node-info-poller.ts`（462 行）：每 2s 轮询各节点 `/v1/node-info`，失败退避 4/8/16/30s——**Electron 唯一自发的服务数据 HTTP**。
- 外围：`connector/index.ts:134,170,179` 连接初始化/重启/销毁（串行化防竞态）、`ipc/safe-handle.ts` 类型安全 IPC 工厂、`main.ts`（249 行）入口、`nvpair-command.ts` 生成 PATH 上的 `nvpair` 命令、`tray.ts`/`updater/`/`model-hub/`。

## 外部连接

向上两条 API 面：`window.pairApi`（服务数据，契约在 `desktop/src/shared/types/ws-channels.ts` 的 `WsInvokeChannelMap`/`WsPushChannelMap`）与 `window.windowApi`（Electron 原生，契约在 `ipc-channels.ts:158 行`，窗口/托盘/剪贴板/服务生命周期）。向下经 `JsonRpcSubprocess` 连 broker 一个进程，broker 再管 worker 树。macOS 还有第三连接：`desktop/native/PrivilegedHelper/main.swift:38` 的 `networkedBinaries` 七项（`:53` `legacyNetworkedBinaries` 只回收旧名）经 `socketfilterfw` 加防火墙规则，与 `desktop/src/shared/constants/modular-binaries.ts:42` 的 `needsFirewallAccess` 由 `service-contracts:check`（`desktop/package.json:34`）双端校验；`legacyNetworkedBinaries` 只回收旧版 `ollama-proxy`/`lmstudio-proxy` 授权。

## 数据流

命令下、事件上（`desktop/docs/architecture.md:50-68`）：UI 调 `pairApi` → preload 经 `service-bridge:invoke` 信封过 IPC → `empty-handlers.ts` 分发 → JSON-RPC 请求 broker → 响应回程；后端通知反向进 `ModularBridgeState`，状态树 diff 出类型化 push 事件回渲染层 store。启动序列：supervisor spawn broker → 等 `app:ready` 通知才报"已连接"——proxy 是异步能力，迟到或失败不算 broker 启动失败（`desktop/docs/architecture.md:70-77`）；`app:ready` 超时则打开 Settings > Service 暴露失败并保留重启/日志操作，迟到通知可恢复连接态。

## 设计决策

- **状态树单点**：2634 行的 ModularBridgeState 把"多子进程异构 JSON"压成"单一可订阅强类型快照"——渲染层永远消费归一状态，不感知进程边界。
- **乐观 UI 承认后端沉默**：`desktop/src/ui/stores/pending-actions.store.ts`（362 行）点击即翻转禁用态——因为命令是 fire-and-forget（`engine-api.ts` 注释：错误走 `errors:update` 推送，状态走推送不走命令响应），远程节点反馈更滞后。
- **清单即边界**：cli-bin manifest 校验哈希，手工塞二进制会被拒——供给链约束做进监督器。
- **平台三值归一**：`desktop/src/shared/utils/platform.ts` 非 win32/darwin 一律 linux，杜绝第四种分支。

## 新人提示

改 IPC 先分清两套契约（ws-channels 服务数据 vs ipc-channels Electron 原生），新通道必须两头登记；handler 一律走 `safe-handle.ts` 工厂拿类型校验。渲染层加状态先看 17 个 store 有没有近邻领域（`connection`/`engine-status`/`discovered-nodes`/`workloads`/`metrics`...），zustand 切分纪律见 `.cursor/rules/renderer-stores.mdc`。测试：`desktop/tests/` 模块化用例 + `npm run typecheck` 三段（`desktop/package.json:24`）。图谱层 L12-L14 三层即本篇的四层切法（主进程/渲染/共享契约）。
